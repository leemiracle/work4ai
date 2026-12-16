# Page: Overview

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

# Page: Key Results & Pareto Frontier

# Key Results & Pareto Frontier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/stt_pareto_frontier.png](assets/stt_pareto_frontier.png)
- [assets/stt_pareto_frontier_p95.png](assets/stt_pareto_frontier_p95.png)

</details>



This page presents the primary benchmark results showing latency and accuracy performance across STT services. The Pareto frontier analysis reveals which services offer optimal trade-offs between response speed (TTFS) and transcription quality (Semantic WER). For detailed explanations of TTFS measurement and Semantic WER evaluation, see [Core Concepts](#1.2). For instructions on generating these results yourself, see [Getting Started](#2) and [Complete Benchmarking Workflow](#6.1).

## Benchmark Results

These results are based on 1000 samples from the `pipecat-ai/smart-turn-data-v3.1-train` dataset, measuring both TTFS latency and Semantic WER accuracy across 10 STT services.

| Service | Transcripts | Perfect | WER Mean | Pooled WER | TTFS Median | TTFS P95 | TTFS P99 |
|---------|-------------|---------|----------|------------|-------------|----------|----------|
| `assemblyai` | 99.8% | 66.8% | 3.49% | 3.02% | 256ms | 362ms | 417ms |
| `aws` | 100.0% | 77.4% | 1.68% | 1.75% | 1136ms | 1527ms | 1897ms |
| `azure` | 100.0% | 82.9% | 1.21% | 1.18% | 1016ms | 1345ms | 1791ms |
| `cartesia` | 99.9% | 60.5% | 3.92% | 4.36% | 266ms | 364ms | 898ms |
| `deepgram` | 99.8% | 76.5% | 1.71% | 1.62% | 247ms | 298ms | 326ms |
| `elevenlabs` | 99.7% | 81.3% | 3.16% | 3.12% | 281ms | 348ms | 407ms |
| `google` | 100.0% | 69.0% | 2.84% | 2.85% | 878ms | 1155ms | 1570ms |
| `openai` | 99.3% | 75.9% | 3.24% | 3.06% | 637ms | 965ms | 1655ms |
| `soniox` | 99.8% | 84.1% | 1.25% | 1.29% | 249ms | 281ms | 310ms |
| `speechmatics` | 99.7% | 83.2% | 1.40% | 1.07% | 495ms | 676ms | 736ms |

**Sources:** [README.md:5-20]()

## Pareto Frontier Visualizations

The Pareto frontier identifies services that offer the best trade-offs—no other service achieves both lower latency and lower WER. Services on this frontier represent efficient choices depending on whether you prioritize speed or accuracy.

### Typical Latency (Median TTFS)

![STT Service Pareto Frontier - Median](assets/stt_pareto_frontier.png)

This plot shows the trade-off using median TTFS, representing typical latency under normal conditions. Services closer to the bottom-left corner (lower latency, lower WER) are generally preferable.

### Production Latency (P95 TTFS)

![STT Service Pareto Frontier - P95](assets/stt_pareto_frontier_p95.png)

**P95 latency matters more than median for production voice agents.** This plot shows the 95th percentile—meaning 5% of interactions will experience latency above this threshold. Even occasional high latency can break conversational flow, so P95 reveals which services maintain consistent performance under load.

**Key insight:** A service with excellent median but poor P95 indicates inconsistent performance. For voice agents where every interaction matters, P95 is the more reliable metric for production deployment.

**Sources:** [README.md:22-34]()

## Interpreting the Results

### Services on the Pareto Frontier

Looking at the P95 plot, the services on or near the Pareto frontier include:

- **`soniox`**: Best accuracy (1.29% Pooled WER) with excellent P95 latency (281ms)
- **`deepgram`**: Best P95 latency (298ms) with good accuracy (1.62% WER)
- **`speechmatics`**: Strong accuracy (1.07% WER) with moderate P95 latency (676ms)

Services not on the frontier (like `aws` or `google`) may excel in one dimension but are dominated by frontier services that achieve better performance in both dimensions.

### Choosing a Service

Your choice depends on your application's priorities:

- **Latency-critical applications** (real-time conversation): Choose `deepgram` or `soniox` for sub-300ms P95 latency
- **Accuracy-critical applications** (transcription quality): Choose `speechmatics`, `azure`, or `soniox` for sub-1.5% Pooled WER
- **Balanced requirements**: `soniox` offers the best of both worlds (281ms P95, 1.29% WER)

**Sources:** [README.md:22-34]()

## Metrics Reference

| Metric | Description | Importance |
|--------|-------------|------------|
| **Transcripts** | Percentage of samples with successful transcriptions | Reliability indicator |
| **Perfect** | Samples with 0% Semantic WER | Quality ceiling metric |
| **WER Mean** | Average Semantic WER across samples | Individual sample quality |
| **Pooled WER** | Total errors ÷ total reference words | Overall accuracy (most reliable) |
| **TTFS Median** | Typical latency (50th percentile) | Normal performance |
| **TTFS P95** | 95th percentile latency | Production readiness ⭐ |
| **TTFS P99** | 99th percentile latency | Worst-case scenarios |

> **Note:** Pooled WER is more reliable than WER Mean because it weights each sample by the number of words, preventing short samples from disproportionately affecting the average.

**Sources:** [README.md:36-50]()

## Results Generation Pipeline

The following diagram shows how benchmark results are computed from raw measurements stored in the database:

```mermaid
graph TB
    subgraph "Database Tables (results.db)"
        Samples["samples<br/>(audio metadata)"]
        BenchmarkResults["benchmark_results<br/>(TTFS + transcriptions)"]
        GroundTruths["ground_truths<br/>(reference text)"]
        WERMetrics["wer_metrics<br/>(S/D/I counts)"]
    end
    
    subgraph "Statistical Aggregation (Statistics class)"
        GroupByService["Group by service_name"]
        TTFSCalc["Calculate TTFS percentiles:<br/>median, P95, P99"]
        WERCalc["Calculate WER statistics:<br/>Mean, Pooled, Perfect %"]
        TranscriptRate["Calculate success rate"]
    end
    
    subgraph "Report Generation (report command)"
        ComparisonTable["Service Comparison Table"]
        ParetoData["Pareto Frontier Data"]
        DetailedBreakdown["Per-Service Breakdowns"]
    end
    
    subgraph "Visualization"
        ParetoPlot["Pareto Frontier Plots<br/>(matplotlib)"]
        CSVExport["validation_full.csv"]
        TextSummary["validation_summary.txt"]
    end
    
    BenchmarkResults --> GroupByService
    WERMetrics --> GroupByService
    GroundTruths --> GroupByService
    Samples --> GroupByService
    
    GroupByService --> TTFSCalc
    GroupByService --> WERCalc
    GroupByService --> TranscriptRate
    
    TTFSCalc --> ComparisonTable
    WERCalc --> ComparisonTable
    TranscriptRate --> ComparisonTable
    
    ComparisonTable --> ParetoData
    ComparisonTable --> DetailedBreakdown
    
    ParetoData --> ParetoPlot
    ComparisonTable --> TextSummary
    DetailedBreakdown --> CSVExport
```

**Technical Details:**

- **`benchmark_results` table**: Contains per-sample TTFS measurements and transcriptions from the `BenchmarkRunner` ([src/stt_benchmark/runner.py]())
- **`wer_metrics` table**: Stores Semantic WER error counts (substitutions, deletions, insertions) calculated by the `SemanticWER` class ([src/stt_benchmark/wer/semantic_wer.py]())
- **`Statistics` class**: Performs aggregation using numpy percentile calculations for TTFS and weighted WER computation ([src/stt_benchmark/analysis/statistics.py]())
- **`report` command**: Generates all output formats using the `Report` class ([src/stt_benchmark/cli/report.py]())
- **Pareto frontier**: Identified by finding non-dominated points in the (WER, TTFS) space ([src/stt_benchmark/analysis/plot.py]())

**Sources:** [README.md:5-50](), [src/stt_benchmark/analysis/statistics.py](), [src/stt_benchmark/cli/report.py]()

## Pooled WER vs Mean WER

```mermaid
graph LR
    subgraph "Sample 1 (50 words)"
        S1Ref["Reference: 50 words"]
        S1Hyp["Hypothesis: 5 errors"]
        S1WER["WER = 10%"]
    end
    
    subgraph "Sample 2 (5 words)"
        S2Ref["Reference: 5 words"]
        S2Hyp["Hypothesis: 1 error"]
        S2WER["WER = 20%"]
    end
    
    subgraph "Mean WER Calculation"
        MeanCalc["(10% + 20%) / 2 = 15%"]
    end
    
    subgraph "Pooled WER Calculation"
        PooledCalc["(5 + 1) / (50 + 5) = 10.9%"]
        PooledNote["Weighted by word count<br/>More representative"]
    end
    
    S1WER --> MeanCalc
    S2WER --> MeanCalc
    
    S1Ref --> PooledCalc
    S1Hyp --> PooledCalc
    S2Ref --> PooledCalc
    S2Hyp --> PooledCalc
    
    PooledCalc --> PooledNote
    
    style PooledNote fill:#f9f9f9
```

**Pooled WER** is the preferred metric because it prevents short samples with high WER from disproportionately inflating the average. This is particularly important when benchmarking on datasets with variable-length audio samples.

**Sources:** [README.md:43](), [src/stt_benchmark/analysis/statistics.py]()

## Using These Results

### For Service Selection

The results table and Pareto frontier plots directly inform STT service selection for production voice agents. Consider:

1. **Budget constraints**: Higher-accuracy services may have higher API costs per minute
2. **Application type**: Real-time conversation requires lower P95 latency than batch transcription
3. **Language support**: Not all services support all languages (see [Supported STT Services](#9))

### For Pipecat Configuration

The P95 and P99 TTFS values can be used directly in Pipecat's `ttfs_p99_latency` configuration parameter (Pipecat 0.0.102+). This allows the pipeline to wait for STT results before sending audio to TTS, preventing cut-offs. See [Pipecat Integration](#4.3) for details.

```python
# Example: Using Deepgram with P99 latency from benchmarks
service = DeepgramSTTService(
    api_key=api_key,
    ttfs_p99_latency=0.326  # 326ms from benchmark results
)
```

### For Provider Verification

STT service providers can verify these benchmark results using the `export` command, which generates a complete audit package including audio files, transcriptions, and ground truth. See [Provider Verification](#9.2) for details.

**Sources:** [README.md:52-54]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/measuring-ttfs.md](docs/measuring-ttfs.md)

</details>



This page explains the fundamental concepts underlying the STT Benchmark system: **TTFS latency measurement**, **Semantic WER evaluation**, and **ground truth generation**. Understanding these concepts is essential for interpreting benchmark results and making informed decisions about STT service selection for production voice agents.

For detailed measurement methodology, see [TTFS Measurement Deep Dive](#4). For evaluation details, see [Semantic WER Evaluation](#5). For operational workflows, see [Workflows & Best Practices](#6).

---

## TTFS (Time To Final Segment) Latency

### What TTFS Measures

TTFS is the time from when a user **stops speaking** to when the **final transcription segment** is received. This is fundamentally different from request/response latency because streaming STT services receive continuous audio input and emit multiple partial transcripts over time.

For voice agents, TTFS directly determines how quickly the agent can respond to the user. A service with 300ms TTFS can respond 500ms faster than one with 800ms TTFS—a difference that significantly impacts conversational naturalness.

**Sources:** [README.md:98-127](), [docs/measuring-ttfs.md:42-53]()

### How TTFS is Measured

The benchmark measures TTFS using Voice Activity Detection (VAD) to determine when the user actually stopped speaking, then calculates the delay until the final transcript arrives.

#### TTFS Measurement Pipeline

```mermaid
graph TB
    subgraph "Audio Playback & Detection"
        AudioFile["Audio File<br/>(16kHz PCM)"]
        SyntheticInput["SyntheticInput<br/>Transport"]
        SileroVAD["Silero VAD"]
    end
    
    subgraph "Speech Boundary Detection"
        StartEvent["VADUserStartedSpeaking<br/>event (t=0)"]
        ActualEnd["Actual speech ends<br/>(user stops speaking)"]
        StopEvent["VADUserStoppedSpeaking<br/>Frame event"]
        SpeechEndCalc["speech_end_time =<br/>stop_event.timestamp - stop_secs"]
    end
    
    subgraph "STT Service Processing"
        STTService["STT Service<br/>(via pipecat-ai)"]
        Partial1["TranscriptionFrame<br/>(partial 1)"]
        Partial2["TranscriptionFrame<br/>(partial 2)"]
        FinalFrame["TranscriptionFrame<br/>(final segment, T3)"]
    end
    
    subgraph "Metrics Collection"
        MetricsCollector["MetricsCollector<br/>Observer"]
        TTFSCalc["TTFS =<br/>T3 - speech_end_time"]
        BenchmarkResults["benchmark_results<br/>table"]
    end
    
    AudioFile --> SyntheticInput
    SyntheticInput --> SileroVAD
    SyntheticInput --> STTService
    
    SileroVAD --> StartEvent
    StartEvent --> ActualEnd
    ActualEnd --> StopEvent
    StopEvent --> SpeechEndCalc
    
    STTService --> Partial1
    STTService --> Partial2
    STTService --> FinalFrame
    
    SpeechEndCalc --> TTFSCalc
    FinalFrame --> TTFSCalc
    TTFSCalc --> MetricsCollector
    MetricsCollector --> BenchmarkResults
```

**Key calculation components:**

| Component | Value | Description |
|-----------|-------|-------------|
| `speech_end_time` | `stop_event.timestamp - stop_secs` | When user actually stopped speaking |
| `final_transcript_time` | `T3` | When final `TranscriptionFrame` arrives |
| **TTFS** | `T3 - speech_end_time` | Time to final segment |
| `stop_secs` | Default: 0.2s | VAD stop delay (configurable) |

**Why the final transcript?** Streaming STT services emit multiple `TranscriptionFrame` objects as audio is processed. We cannot determine when the service finalized audio for intermediate transcripts, so we measure from the final segment and use VAD to establish when the user stopped speaking.

**Sources:** [README.md:98-127](), [docs/measuring-ttfs.md:42-53](), [src/stt_benchmark/benchmark.py]()

### TTFS Metrics and Percentiles

The system calculates three percentile statistics from TTFS measurements across all samples:

| Metric | Definition | Use Case |
|--------|------------|----------|
| **TTFS Median** | 50th percentile | Typical latency for most interactions |
| **TTFS P95** | 95th percentile | Worst-case latency users regularly encounter |
| **TTFS P99** | 99th percentile | Extreme worst-case latency |

**For production voice agents, P95 is the most important metric.** Even if only 5% of interactions have high latency, this can break conversational flow. A service with excellent median but poor P95 indicates inconsistent performance.

#### TTFS Quality Assessment

| TTFS Range | Assessment | Conversational Impact |
|------------|------------|----------------------|
| < 300ms | Excellent | Natural conversational flow |
| 300-500ms | Good | Acceptable for most applications |
| 500-800ms | Fair | Noticeable latency |
| > 800ms | Poor | Breaks conversational rhythm |

**Sources:** [README.md:36-50](), [docs/measuring-ttfs.md:92-104](), [docs/analysis.md:240-248]()

### Using TTFS Results with Pipecat

The P99 TTFS value can be used directly in Pipecat's `ttfs_p99_latency` service configuration (Pipecat 0.0.102+). This tells the context aggregator how long to wait for final transcripts before proceeding to LLM inference.

```python
stt = DeepgramSTTService(
    api_key=os.getenv("DEEPGRAM_API_KEY"),
    ttfs_p99_latency=0.326,  # From benchmark results
)
```

**Sources:** [docs/measuring-ttfs.md:31-40](), [README.md:52-54]()

---

## Semantic WER (Word Error Rate)

### What Semantic WER Measures

Semantic WER evaluates transcription accuracy by focusing on **meaning preservation** rather than exact word matching. It measures errors that would impact an LLM agent's understanding of user intent, ignoring superficial differences that don't affect meaning.

Traditional WER penalizes all word differences equally. For example, "gonna" vs "going to" counts as 2 errors. Semantic WER recognizes these as semantically equivalent and counts 0 errors.

**Sources:** [README.md:129-143]()

### Semantic vs Traditional WER

The system uses Claude 3.5 Sonnet to perform semantic analysis rather than string matching:

| Ignored (Not Errors) | Counted (Errors) |
|---------------------|------------------|
| Punctuation, capitalization | Word substitutions that change meaning |
| Contractions ("don't" → "do not") | Nonsense/hallucinated words |
| Singular/plural ("license" → "licenses") | Missing words that change intent |
| Filler words ("um", "uh", "like") | Wrong names, numbers |
| Number formats ("3" → "three") | Negations ("is" → "isn't") |
| Equivalent phrasings | Factual errors |

This approach produces accuracy metrics that reflect real-world impact on conversational AI applications, where meaning matters more than literal word matching.

**Sources:** [README.md:129-143]()

### Semantic WER Calculation Flow

```mermaid
graph TB
    subgraph "Input Data"
        GroundTruthTable["ground_truths table<br/>(reference transcriptions)"]
        BenchmarkTable["benchmark_results table<br/>(STT transcriptions)"]
    end
    
    subgraph "Normalization"
        NormGT["normalize_text()<br/>Reference"]
        NormHyp["normalize_text()<br/>Hypothesis"]
    end
    
    subgraph "Claude Evaluation"
        ClaudeClient["Anthropic Claude Client<br/>(claude-3-5-sonnet)"]
        SemanticPrompt["Semantic comparison prompt<br/>with evaluation rules"]
        
        Classification["Error Classification:<br/>• Substitutions<br/>• Deletions<br/>• Insertions"]
        
        ReasoningTrace["Full reasoning trace<br/>(stored for debugging)"]
    end
    
    subgraph "WER Calculation"
        WERFormula["WER =<br/>(S + D + I) / R"]
        WERPercent["WER as percentage"]
    end
    
    subgraph "Persistence"
        WERMetrics["wer_metrics table<br/>• sample_id<br/>• service_name<br/>• wer<br/>• substitutions<br/>• deletions<br/>• insertions<br/>• reference_words"]
        
        SemanticTraces["semantic_wer_traces table<br/>• trace_id<br/>• sample_id<br/>• service_name<br/>• claude_reasoning"]
    end
    
    GroundTruthTable --> NormGT
    BenchmarkTable --> NormHyp
    
    NormGT --> ClaudeClient
    NormHyp --> ClaudeClient
    
    ClaudeClient --> SemanticPrompt
    SemanticPrompt --> Classification
    SemanticPrompt --> ReasoningTrace
    
    Classification --> WERFormula
    WERFormula --> WERPercent
    
    WERPercent --> WERMetrics
    ReasoningTrace --> SemanticTraces
```

**Formula components:**
- **S** = Substitutions (wrong words)
- **D** = Deletions (missing words)
- **I** = Insertions (extra words)
- **R** = Reference word count
- **WER** = (S + D + I) / R

**Sources:** [src/stt_benchmark/semantic_wer.py](), [README.md:129-143]()

### WER Quality Tiers

The system classifies transcription quality into four tiers based on Semantic WER percentage:

| WER Range | Quality Tier | Description |
|-----------|--------------|-------------|
| < 3% | **Excellent** | Minimal errors, production-ready |
| 3-5% | **Good** | Occasional errors, acceptable for most use cases |
| 5-10% | **Fair** | Some accuracy issues, may need review |
| > 10% | **Poor** | Significant errors, likely problematic |

#### WER Metric Variants

The system calculates two WER variants:

| Metric | Calculation | Use Case |
|--------|-------------|----------|
| **WER Mean** | Average WER across all samples | Overall performance, affected by outliers |
| **Pooled WER** | Total errors / total reference words | Weighted by utterance length, more stable with small sample sizes |

**Sources:** [README.md:36-50](), [docs/analysis.md:249-264]()

---

## Ground Truth

### What Ground Truth Is

Ground truth is the reference transcription used as the "correct answer" for calculating WER. It represents what was actually said in the audio sample, against which STT service outputs are compared.

The benchmark uses **Gemini 2.0 Flash Exp** to generate ground truth transcriptions, with optional human review and correction workflows for quality assurance.

**Sources:** [README.md:68-69](), [docs/analysis.md:105-123]()

### Ground Truth Generation

```mermaid
graph LR
    subgraph "Audio Samples"
        AudioFiles["stt_benchmark_data/audio/<br/>(16kHz PCM files)"]
    end
    
    subgraph "Generation Methods"
        DirectGen["ground-truth command<br/>Direct generation"]
        IterativeGen["ground-truth iterate<br/>Batch generation"]
    end
    
    subgraph "AI Transcription"
        GeminiClient["GeminiTranscriber<br/>(gemini-2.0-flash-exp)"]
        GoogleAPI["Google Gemini API"]
    end
    
    subgraph "Storage Paths"
        DirectDB["ground_truths table<br/>(immediate save)"]
        JSONLFiles["ground_truth_runs/<br/>JSONL files<br/>(for review)"]
    end
    
    subgraph "Quality Assurance"
        ReviewCmd["ground-truth review<br/>(human validation)"]
        NotesFile["_notes.jsonl<br/>(corrections)"]
        ImportCmd["ground-truth import<br/>(merge corrections)"]
    end
    
    AudioFiles --> DirectGen
    AudioFiles --> IterativeGen
    
    DirectGen --> GeminiClient
    IterativeGen --> GeminiClient
    
    GeminiClient --> GoogleAPI
    GoogleAPI --> GeminiClient
    
    DirectGen --> DirectDB
    IterativeGen --> JSONLFiles
    
    JSONLFiles --> ReviewCmd
    ReviewCmd --> NotesFile
    NotesFile --> ImportCmd
    ImportCmd --> DirectDB
```

**Two ground truth workflows:**

1. **Direct generation** (`ground-truth` command): Gemini transcriptions saved directly to `ground_truths` table. Fast path for production use.

2. **Iterative refinement** (`ground-truth iterate` → `review` → `import`): 
   - Generate JSONL files with Gemini transcriptions
   - Human review with audio playback
   - Save corrections to `_notes.jsonl`
   - Import with automatic correction merging
   - Maintains audit trail (both AI and corrected text)

**Sources:** [src/stt_benchmark/ground_truth.py](), [docs/analysis.md:201-236]()

### Why Ground Truth Matters

Ground truth quality directly impacts WER calculation accuracy:

- **High-quality ground truth** → Reliable accuracy metrics → Confident service selection decisions
- **Low-quality ground truth** → Noisy metrics → Incorrect service rankings

The iterative review workflow exists because even advanced LLMs like Gemini can make transcription errors, especially with:
- Accents or dialects
- Technical terminology
- Proper nouns
- Background noise

For production benchmarks, human review of ground truth on a representative sample (50-100 samples) is recommended.

**Sources:** [docs/analysis.md:201-236]()

---

## Production Implications

Understanding these core concepts enables informed STT service selection based on production requirements:

### Decision Matrix

| Production Requirement | Primary Metric | Quality Threshold |
|------------------------|---------------|-------------------|
| Real-time voice agent | TTFS P95 | < 400ms |
| Interactive voice response | TTFS Median | < 500ms |
| LLM agent accuracy | Semantic WER | < 5% |
| Transcription logging | Semantic WER | < 10% |
| Cost optimization | Balance TTFS + WER | Pareto frontier |

### Pareto Frontier Analysis

Services on the Pareto frontier represent optimal trade-offs—no other service performs better on both latency and accuracy. Services not on the frontier are strictly dominated by at least one other option.

The benchmark generates Pareto frontier plots showing:
- **Median TTFS vs Pooled WER**: Typical performance trade-off
- **P95 TTFS vs Pooled WER**: Worst-case performance trade-off (more important for production)

**Sources:** [README.md:22-34](), [src/stt_benchmark/analysis/pareto.py]()

### Metric Interpretation for Voice Agents

When evaluating STT services for production voice agents:

1. **Start with P95 TTFS**: Filter services that meet latency requirements
2. **Compare Semantic WER**: Among services meeting latency threshold, choose best accuracy
3. **Validate consistency**: Check P99 vs P95 spread (large gap = inconsistent performance)
4. **Verify coverage**: Ensure ≥99% transcript success rate (avoid services with frequent failures)

**Sources:** [README.md:34-50](), [docs/analysis.md:238-264]()

---

**Sources:** [README.md:1-259](), [docs/analysis.md:1-397](), [docs/measuring-ttfs.md:1-108](), [src/stt_benchmark/]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the installation of the STT Benchmark system, including prerequisite software, dependency installation via `uv`, project structure, and environment file setup. For configuring API keys for STT services and AI models, see [Service Configuration](#2.2). For running your first benchmark, see [Quick Start Guide](#2.3).

## Prerequisites

The STT Benchmark system requires the following software to be installed on your system before beginning installation:

| Prerequisite | Version Required | Purpose |
|--------------|------------------|---------|
| Python | 3.10, 3.11, or 3.12 | Runtime environment |
| uv | Latest stable | Python package installer and virtual environment manager |
| Git | Any recent version | Repository cloning |

### Python Version Support

The system officially supports Python versions 3.10 through 3.12, as defined in [pyproject.toml:6]():

```
requires-python = ">=3.10,<3.13"
```

**Note:** The README.md states Python 3.12+ is required, but the project configuration actually supports 3.10+. Python 3.12 is recommended for best compatibility.

### Installing uv

`uv` is a fast Python package installer and project manager developed by Astral. It is required for installing dependencies and managing the project's virtual environment.

Install `uv` following the official documentation at: https://docs.astral.sh/uv/

**Verification:**
```bash
uv --version
```

Sources: [README.md:80](), [pyproject.toml:6]()

## Installation Steps

### Installation Workflow Diagram

```mermaid
graph TB
    Start["Start Installation"]
    Clone["git clone repository"]
    Navigate["cd stt-benchmark"]
    UVSync["uv sync"]
    CopyEnv["cp env.example .env"]
    Verify["uv run stt-benchmark --help"]
    Complete["Installation Complete"]
    
    Start --> Clone
    Clone --> Navigate
    Navigate --> UVSync
    UVSync --> CopyEnv
    CopyEnv --> Verify
    Verify --> Complete
    
    UVSync -.->|"Creates"| VenvDir[".venv/"]
    UVSync -.->|"Reads"| PyProject["pyproject.toml"]
    UVSync -.->|"Installs"| Dependencies["Core dependencies"]
    CopyEnv -.->|"Creates"| EnvFile[".env"]
    CopyEnv -.->|"Template from"| EnvExample["env.example"]
    
    style PyProject fill:#f9f9f9
    style EnvFile fill:#f9f9f9
    style VenvDir fill:#f9f9f9
```

Sources: [README.md:78-86]()

### Step 1: Clone Repository

```bash
git clone https://github.com/pipecat-ai/stt-benchmark
cd stt-benchmark
```

This creates a local copy of the repository and navigates into the project directory.

### Step 2: Install Dependencies

```bash
uv sync
```

The `uv sync` command performs the following operations:

1. **Creates virtual environment**: Automatically creates a `.venv/` directory containing an isolated Python environment
2. **Reads project configuration**: Parses [pyproject.toml]() to determine all required dependencies
3. **Installs dependencies**: Downloads and installs all packages listed in the `dependencies` section
4. **Generates lock file**: Creates or updates `uv.lock` to ensure reproducible installations

**What gets installed:**
- Core application dependencies (see [Dependency Architecture](#dependency-architecture) below)
- All STT provider integrations via `pipecat-ai` extras
- CLI framework (`typer`, `rich`)
- Database layer (`aiosqlite`)
- AI model clients (`anthropic`, `google-genai`)

**Optional dependency groups:**

```bash
# Install development tools (pytest, ruff, mypy)
uv sync --extra dev

# Install visualization tools (matplotlib)
uv sync --extra viz

# Install all optional dependencies
uv sync --all-extras
```

Sources: [README.md:85](), [pyproject.toml:22-59]()

### Step 3: Environment File Setup

```bash
cp env.example .env
```

This creates a `.env` file from the template. The `.env` file is excluded from version control via [.gitignore:30]() and will contain your API keys.

**Important:** Do not commit `.env` to version control. It is listed in `.gitignore` to prevent accidental exposure of API credentials.

The `.env` file structure and API key configuration is covered in detail in [Service Configuration](#2.2).

Sources: [README.md:90-94](), [.gitignore:30]()

### Step 4: Verify Installation

```bash
uv run stt-benchmark --help
```

This command verifies that:
1. The `stt-benchmark` CLI entry point is correctly registered (defined in [pyproject.toml:62]())
2. Dependencies are properly installed
3. The Python environment is functional

**Expected output:**
```
Usage: stt-benchmark [OPTIONS] COMMAND [ARGS]...
```

If this command succeeds, installation is complete.

Sources: [pyproject.toml:61-62]()

## Dependency Architecture

The following diagram shows how dependencies are organized and how they map to system components:

```mermaid
graph TB
    subgraph "pyproject.toml Configuration"
        ProjectDeps["[project.dependencies]"]
        DevDeps["[project.optional-dependencies.dev]"]
        VizDeps["[project.optional-dependencies.viz]"]
    end
    
    subgraph "Core Runtime Dependencies"
        Pipecat["pipecat-ai[...20+ extras]"]
        Datasets["datasets"]
        Storage["aiosqlite"]
        CLI["typer, rich"]
        AI["anthropic, google-genai"]
        Utils["loguru, numpy, scipy, librosa"]
        Interactive["readchar"]
    end
    
    subgraph "System Components"
        BenchRunner["BenchmarkRunner<br/>(stt_benchmark/cli/run.py)"]
        GTGen["GeminiTranscriber<br/>(stt_benchmark/cli/ground_truth.py)"]
        WERCalc["SemanticWERCalculator<br/>(stt_benchmark/cli/wer.py)"]
        DataDownload["DatasetDownloader<br/>(stt_benchmark/cli/download.py)"]
        CLIMain["CLI Entry Point<br/>(stt_benchmark/cli/main.py)"]
        Database["DatabaseStorage<br/>(stt_benchmark/storage/database.py)"]
        GTReview["Interactive Review<br/>(ground_truth.py review command)"]
    end
    
    ProjectDeps --> Pipecat
    ProjectDeps --> Datasets
    ProjectDeps --> Storage
    ProjectDeps --> CLI
    ProjectDeps --> AI
    ProjectDeps --> Utils
    ProjectDeps --> Interactive
    
    Pipecat --> BenchRunner
    AI --> GTGen
    AI --> WERCalc
    Datasets --> DataDownload
    CLI --> CLIMain
    Storage --> Database
    Interactive --> GTReview
    Utils --> BenchRunner
    Utils --> GTGen
    
    DevDeps -.->|"pytest, ruff, mypy"| Testing["Testing & Linting"]
    VizDeps -.->|"matplotlib"| Plotting["Pareto Plots"]
    
    style ProjectDeps fill:#f9f9f9
    style DevDeps fill:#f9f9f9
    style VizDeps fill:#f9f9f9
```

Sources: [pyproject.toml:22-59]()

### Core Dependencies Breakdown

| Dependency Package | Version Constraint | Purpose | Used By |
|-------------------|-------------------|---------|---------|
| `pipecat-ai[...]` | >=0.0.101 | STT provider abstraction, VAD, transport | `run` command, BenchmarkRunner |
| `datasets` | >=2.16.0,<3.0.0 | HuggingFace dataset loading | `download` command |
| `aiosqlite` | >=0.19.0 | Async SQLite database access | DatabaseStorage, all commands |
| `typer` | >=0.9.0 | CLI framework | CLI entry point, all commands |
| `rich` | >=13.0.0 | Terminal formatting, tables, progress | Report generation, CLI output |
| `anthropic` | >=0.76.0 | Claude API client | `wer` command, Semantic WER evaluation |
| `google-genai` | >=0.3.0 | Gemini API client | `ground-truth` command |
| `readchar` | >=4.0.0 | Keyboard input handling | `ground-truth review` interactive mode |
| `scipy`, `librosa` | >=1.11.0 | Audio processing | Audio file handling |
| `numpy` | >=1.26.0 | Numerical operations | Statistics, WER calculations |
| `loguru` | >=0.7.0 | Logging framework | All components |

### Pipecat STT Provider Extras

The `pipecat-ai` dependency includes 20+ provider extras, each enabling a specific STT service:

```python
"pipecat-ai[assemblyai,aws,azure,cartesia,deepgram,elevenlabs,fal,gladia,google,gradium,groq,hathora,nvidia,openai,sambanova,sarvam,soniox,speechmatics,whisper,silero,soundfile]"
```

Each extra installs the provider-specific client library (e.g., `assemblyai` extra installs the AssemblyAI Python SDK). The `silero` extra provides VAD functionality, and `soundfile` enables audio file I/O.

Sources: [pyproject.toml:24]()

## Directory Structure After Installation

```mermaid
graph TB
    Root["stt-benchmark/"]
    
    Src["src/stt_benchmark/"]
    CLI["src/stt_benchmark/cli/"]
    Analysis["src/stt_benchmark/analysis/"]
    Storage["src/stt_benchmark/storage/"]
    
    Venv[".venv/"]
    EnvFile[".env"]
    EnvExample["env.example"]
    PyProject["pyproject.toml"]
    UVLock["uv.lock"]
    GitIgnore[".gitignore"]
    
    DataDir["stt_benchmark_data/<br/>(created on first use)"]
    AudioDir["stt_benchmark_data/audio/"]
    ResultsDB["stt_benchmark_data/results.db"]
    TestDB["stt_benchmark_data/test_results.db"]
    GTRuns["stt_benchmark_data/ground_truth_runs/"]
    
    Root --> Src
    Root --> Venv
    Root --> EnvFile
    Root --> EnvExample
    Root --> PyProject
    Root --> UVLock
    Root --> GitIgnore
    
    Src --> CLI
    Src --> Analysis
    Src --> Storage
    
    Root -.->|"Created by download/run"| DataDir
    DataDir -.-> AudioDir
    DataDir -.-> ResultsDB
    DataDir -.-> TestDB
    DataDir -.-> GTRuns
    
    style Venv fill:#f9f9f9
    style EnvFile fill:#f9f9f9
    style DataDir fill:#f9f9f9
```

### Files Created by Installation

| File/Directory | Created By | Purpose |
|----------------|------------|---------|
| `.venv/` | `uv sync` | Virtual environment containing installed packages |
| `uv.lock` | `uv sync` | Dependency lock file for reproducible installations |
| `.env` | User (via `cp env.example .env`) | API keys and configuration (gitignored) |

### Files Created at Runtime

These files are NOT created during installation but are generated when you first run benchmark commands:

| File/Directory | Created By | Purpose |
|----------------|------------|---------|
| `stt_benchmark_data/` | First `download` or `run` command | Root data directory |
| `stt_benchmark_data/audio/` | `download` command | Downloaded audio samples (PCM format) |
| `stt_benchmark_data/results.db` | First database operation | Production SQLite database |
| `stt_benchmark_data/test_results.db` | First `--test` flag usage | Test isolation database |
| `stt_benchmark_data/ground_truth_runs/` | `ground-truth iterate` command | JSONL iteration files |

All files under `stt_benchmark_data/` are excluded from version control via [.gitignore:53]().

Sources: [.gitignore:49-54](), [README.md:203-210]()

## Environment File Structure

The `.env` file created in Step 3 follows this structure:

```mermaid
graph LR
    EnvExample["env.example<br/>(version controlled)"]
    EnvFile[".env<br/>(gitignored)"]
    Config["get_config()<br/>stt_benchmark/config.py"]
    
    EnvExample -->|"cp"| EnvFile
    EnvFile -->|"Loaded by"| Config
    Config -->|"Provides to"| CLI["CLI Commands"]
    
    subgraph "Environment Variables"
        STTKeys["STT_API_KEY variables<br/>(20+ providers)"]
        GeminiKey["GOOGLE_API_KEY<br/>(ground truth)"]
        ClaudeKey["ANTHROPIC_API_KEY<br/>(semantic WER)"]
    end
    
    EnvFile --> STTKeys
    EnvFile --> GeminiKey
    EnvFile --> ClaudeKey
    
    style EnvFile fill:#f9f9f9
    style Config fill:#f9f9f9
```

**Important:** The `.env` file is empty after creation. You must populate it with API keys before running benchmarks. This process is covered in [Service Configuration](#2.2).

The system uses `pydantic-settings` to load environment variables via a `get_config()` function. The configuration system validates required keys and provides defaults.

Sources: [README.md:88-94](), [.gitignore:30]()

## CLI Entry Point Registration

The installation process registers the `stt-benchmark` CLI command via the project scripts configuration:

```mermaid
graph LR
    PyProject["pyproject.toml<br/>[project.scripts]"]
    EntryPoint["stt-benchmark =<br/>stt_benchmark.cli.main:app"]
    VenvBin[".venv/bin/stt-benchmark"]
    MainApp["stt_benchmark/cli/main.py<br/>app = typer.Typer()"]
    
    PyProject --> EntryPoint
    EntryPoint -->|"uv sync creates"| VenvBin
    VenvBin -->|"Executes"| MainApp
    
    MainApp --> DownloadCmd["@app.command('download')"]
    MainApp --> RunCmd["@app.command('run')"]
    MainApp --> GTCmd["@app.command('ground-truth')"]
    MainApp --> WERCmd["@app.command('wer')"]
    MainApp --> ReportCmd["@app.command('report')"]
    MainApp --> ExportCmd["@app.command('export')"]
    
    style PyProject fill:#f9f9f9
    style MainApp fill:#f9f9f9
```

The entry point maps the shell command `stt-benchmark` to the `app` object in `stt_benchmark/cli/main.py`. This is a `typer.Typer()` application that registers all subcommands.

**Usage after installation:**
```bash
# Run via uv (recommended during development)
uv run stt-benchmark <command>

# Or activate virtual environment first
source .venv/bin/activate
stt-benchmark <command>
```

Sources: [pyproject.toml:61-62]()

## Troubleshooting Installation

### Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `uv: command not found` | uv not installed | Install uv from https://docs.astral.sh/uv/ |
| `Python version mismatch` | Python 3.13+ or <3.10 | Install Python 3.10, 3.11, or 3.12 |
| `uv sync` fails with dependency conflict | Incompatible package versions | Delete `.venv/` and `uv.lock`, re-run `uv sync` |
| `stt-benchmark: command not found` | Virtual environment not activated | Use `uv run stt-benchmark` or activate `.venv` |
| Permission denied on `.env` | File permissions issue | `chmod 600 .env` (restrict to user-only) |

### Verifying Component Installation

You can verify specific components are installed correctly:

```bash
# Check Pipecat installation
uv run python -c "import pipecat; print(pipecat.__version__)"

# Check database module
uv run python -c "import aiosqlite; print('SQLite OK')"

# Check AI clients
uv run python -c "import anthropic; print('Claude client OK')"
uv run python -c "import google.genai; print('Gemini client OK')"

# List all installed packages
uv pip list
```

### Python Version Check

Verify your Python version is compatible:

```bash
python --version
# Should show Python 3.10.x, 3.11.x, or 3.12.x
```

If you have multiple Python versions, you can specify which one `uv` uses:

```bash
uv venv --python 3.12
uv sync
```

Sources: [pyproject.toml:6](), [README.md:80]()

## Next Steps

After completing installation:

1. **Configure API keys**: See [Service Configuration](#2.2) to set up API keys for STT services, Gemini, and Claude
2. **Download samples**: See [Quick Start Guide](#2.3) or the `download` command reference at [#3.1](#3.1)
3. **Run your first benchmark**: See [Quick Start Guide](#2.3) for a complete walkthrough

For detailed information about all available CLI commands, see [CLI Commands Reference](#3).

Sources: [README.md:56-76]()

---

# Page: Service Configuration

# Service Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cli.md](docs/cli.md)
- [env.example](env.example)

</details>



This page explains how to configure API keys and credentials for the STT Benchmark system. After installation (see [Installation](#2.1)), you must configure API keys before running benchmarks, generating ground truth, or calculating semantic WER.

For step-by-step usage instructions after configuration, see [Quick Start Guide](#2.3). For details on specific CLI commands and their requirements, see [CLI Commands Reference](#3).

## Configuration File Setup

The STT Benchmark system uses a `.env` file for all API credentials and configuration. This file is excluded from version control to protect your API keys.

**Initial Setup**

```bash
# Copy the example configuration file
cp env.example .env

# Edit .env to add your API keys
# Use any text editor to populate the required keys
```

The `.env` file is loaded automatically by the CLI when any command is executed. No additional configuration or imports are needed.

**File Location**

The `.env` file must be located in the project root directory (the same directory as `pyproject.toml`). The configuration system searches for this file when the application starts.

Sources: [env.example:1-67](), [README.md:88-94]()

## Service Categories

The benchmark system integrates with three distinct categories of external services, each requiring different API credentials.

```mermaid
graph TB
    EnvFile[".env Configuration File"]
    
    subgraph STT["STT Services (Under Test)"]
        direction TB
        STT1["assemblyai<br/>ASSEMBLYAI_API_KEY"]
        STT2["deepgram<br/>DEEPGRAM_API_KEY"]
        STT3["openai<br/>OPENAI_API_KEY"]
        STT4["azure<br/>AZURE_SPEECH_API_KEY<br/>AZURE_SPEECH_REGION"]
        STT5["aws<br/>AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY<br/>AWS_REGION"]
        STT6["google<br/>GOOGLE_APPLICATION_CREDENTIALS<br/>GOOGLE_LOCATION"]
        STT7["... 14+ more providers"]
    end
    
    subgraph GT["Ground Truth Generation"]
        Gemini["Gemini API<br/>GOOGLE_API_KEY"]
    end
    
    subgraph WER["Semantic WER Evaluation"]
        Claude["Claude API<br/>ANTHROPIC_API_KEY"]
    end
    
    EnvFile --> STT1
    EnvFile --> STT2
    EnvFile --> STT3
    EnvFile --> STT4
    EnvFile --> STT5
    EnvFile --> STT6
    EnvFile --> STT7
    EnvFile --> Gemini
    EnvFile --> Claude
    
    STT1 -.-> RunCmd["stt-benchmark run"]
    STT2 -.-> RunCmd
    STT3 -.-> RunCmd
    STT4 -.-> RunCmd
    STT5 -.-> RunCmd
    STT6 -.-> RunCmd
    STT7 -.-> RunCmd
    
    Gemini -.-> GTCmd["stt-benchmark ground-truth"]
    Claude -.-> WERCmd["stt-benchmark wer"]
```

Sources: [env.example:1-67](), [docs/cli.md:505-512]()

### STT Services (Benchmarking)

STT service credentials are required only for the services you want to benchmark. You do not need to configure all 20+ supported services—only the ones you plan to test with the `run` command.

| Service | Environment Variables | Notes |
|---------|----------------------|-------|
| `assemblyai` | `ASSEMBLYAI_API_KEY` | Single API key |
| `aws` | `AWS_ACCESS_KEY_ID`<br/>`AWS_SECRET_ACCESS_KEY`<br/>`AWS_REGION` | Requires AWS credentials and region |
| `azure` | `AZURE_SPEECH_API_KEY`<br/>`AZURE_SPEECH_REGION` | Requires key and region |
| `cartesia` | `CARTESIA_API_KEY` | Single API key |
| `deepgram` | `DEEPGRAM_API_KEY` | Single API key |
| `deepgram_flux` | `DEEPGRAM_API_KEY` | Uses same Deepgram key |
| `elevenlabs` | `ELEVENLABS_API_KEY` | Single API key |
| `fal` | `FAL_KEY` | Single API key |
| `gladia` | `GLADIA_API_KEY`<br/>`GLADIA_REGION` | Requires key and region |
| `google` | `GOOGLE_APPLICATION_CREDENTIALS`<br/>`GOOGLE_LOCATION` | Path to service account JSON file |
| `gradium` | `GRADIUM_API_KEY`<br/>`GRADIUM_BASE_URL` | Requires key and base URL |
| `groq` | `GROQ_API_KEY` | Single API key |
| `hathora` | `HATHORA_API_KEY` | Single API key |
| `nvidia` | `NVIDIA_API_KEY` | Single API key |
| `openai` | `OPENAI_API_KEY` | Single API key |
| `sambanova` | `SAMBANOVA_API_KEY` | Single API key |
| `sarvam` | `SARVAM_API_KEY` | Single API key |
| `soniox` | `SONIOX_API_KEY` | Single API key |
| `speechmatics` | `SPEECHMATICS_API_KEY`<br/>`SPEECHMATICS_RT_URL` | Requires key and real-time URL |
| `whisper` | No configuration required | Local model |

**Command Usage**: These credentials are used when you run `stt-benchmark run --services <service_name>`.

Sources: [env.example:1-61](), [README.md:146-149](), [docs/cli.md:76-82]()

### Ground Truth Generation (Gemini)

Ground truth generation requires a Google Gemini API key. This is **separate** from the Google Cloud STT credentials.

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `GOOGLE_API_KEY` | Gemini API access for transcription | `ground-truth` command |

**Important Distinction**: 
- `GOOGLE_API_KEY` → Gemini API for ground truth generation
- `GOOGLE_APPLICATION_CREDENTIALS` → Google Cloud STT service for benchmarking

These are two different Google products with different authentication methods. You need `GOOGLE_API_KEY` only if you plan to generate ground truth using the `ground-truth` command.

**Command Usage**: `stt-benchmark ground-truth` (all subcommands: direct generation, `iterate`, `import`, `edit`)

Sources: [env.example:62-63](), [docs/cli.md:505-512]()

### Semantic WER Evaluation (Claude)

Semantic WER calculation requires an Anthropic Claude API key.

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `ANTHROPIC_API_KEY` | Claude API access for semantic comparison | `wer` command |

**Command Usage**: `stt-benchmark wer`

Sources: [env.example:65-66](), [docs/cli.md:505-512]()

## Command-to-Credential Mapping

This diagram shows which API credentials are required for each CLI command, bridging the natural language commands to specific environment variable names in the codebase.

```mermaid
graph LR
    subgraph Commands["CLI Commands"]
        Download["download"]
        Run["run --services &lt;name&gt;"]
        GT["ground-truth"]
        WER["wer"]
        Report["report"]
        Export["export"]
    end
    
    subgraph EnvVars["Environment Variables (.env file)"]
        NoKeys["No API keys required"]
        STTKeys["Service-specific keys:<br/>DEEPGRAM_API_KEY<br/>OPENAI_API_KEY<br/>ASSEMBLYAI_API_KEY<br/>etc."]
        GeminiKey["GOOGLE_API_KEY"]
        ClaudeKey["ANTHROPIC_API_KEY"]
    end
    
    Download --> NoKeys
    Report --> NoKeys
    Export --> NoKeys
    
    Run --> STTKeys
    GT --> GeminiKey
    WER --> ClaudeKey
```

**No Configuration Required**:
- `download` — Downloads audio from HuggingFace (public dataset)
- `report` — Reads from local database
- `export` — Reads from local database

**STT Service Keys Required**:
- `run --services <name>` — Requires credentials for each specified service

**Gemini Key Required**:
- `ground-truth` — All subcommands (generate, iterate, review, import, edit)

**Claude Key Required**:
- `wer` — Semantic WER calculation

Sources: [docs/cli.md:505-512]()

## Configuration Patterns

### Minimal Configuration (Testing Only)

For testing the benchmark system with a single service:

```bash
# .env file - minimal configuration
DEEPGRAM_API_KEY=your_deepgram_key
GOOGLE_API_KEY=your_gemini_key
ANTHROPIC_API_KEY=your_claude_key
```

This allows you to run a complete workflow:
```bash
uv run stt-benchmark download --num-samples 10
uv run stt-benchmark run --services deepgram --limit 10
uv run stt-benchmark ground-truth
uv run stt-benchmark wer
uv run stt-benchmark report
```

Sources: [README.md:58-76]()

### Multi-Service Configuration

For comprehensive benchmarking across multiple providers:

```bash
# .env file - multiple services
DEEPGRAM_API_KEY=your_deepgram_key
OPENAI_API_KEY=your_openai_key
ASSEMBLYAI_API_KEY=your_assemblyai_key
AZURE_SPEECH_API_KEY=your_azure_key
AZURE_SPEECH_REGION=your_azure_region

# Required for ground truth and WER
GOOGLE_API_KEY=your_gemini_key
ANTHROPIC_API_KEY=your_claude_key
```

This enables running benchmarks across multiple services:
```bash
uv run stt-benchmark run --services deepgram,openai,assemblyai,azure
```

Sources: [docs/cli.md:86-91]()

### Services Requiring Multiple Variables

Some services require multiple configuration variables beyond a single API key.

```mermaid
graph TB
    subgraph Simple["Single API Key Services"]
        S1["deepgram → DEEPGRAM_API_KEY"]
        S2["openai → OPENAI_API_KEY"]
        S3["assemblyai → ASSEMBLYAI_API_KEY"]
    end
    
    subgraph Complex["Multi-Variable Services"]
        AWS["aws service"]
        AWSVars["AWS_ACCESS_KEY_ID<br/>AWS_SECRET_ACCESS_KEY<br/>AWS_REGION"]
        
        Azure["azure service"]
        AzureVars["AZURE_SPEECH_API_KEY<br/>AZURE_SPEECH_REGION"]
        
        Google["google service"]
        GoogleVars["GOOGLE_APPLICATION_CREDENTIALS (file path)<br/>GOOGLE_LOCATION"]
        
        Gladia["gladia service"]
        GladiaVars["GLADIA_API_KEY<br/>GLADIA_REGION"]
        
        Speechmatics["speechmatics service"]
        SpeechmaticsVars["SPEECHMATICS_API_KEY<br/>SPEECHMATICS_RT_URL"]
        
        Gradium["gradium service"]
        GradiumVars["GRADIUM_API_KEY<br/>GRADIUM_BASE_URL"]
        
        AWS --> AWSVars
        Azure --> AzureVars
        Google --> GoogleVars
        Gladia --> GladiaVars
        Speechmatics --> SpeechmaticsVars
        Gradium --> GradiumVars
    end
```

**AWS Configuration**:
```bash
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-west-2  # or your preferred region
```

**Google Cloud STT Configuration**:
```bash
# Path to your service account JSON file
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
GOOGLE_LOCATION=us-central1  # or your preferred location
```

**Azure Speech Configuration**:
```bash
AZURE_SPEECH_API_KEY=your_azure_key
AZURE_SPEECH_REGION=eastus  # or your preferred region
```

Sources: [env.example:4-31]()

## Verifying Configuration

### Testing Specific Services

Use the `--test` flag to verify service configurations without affecting production benchmark data:

```bash
# Test a single service with one sample
uv run stt-benchmark run --test --services deepgram --limit 1 --no-skip-existing

# Test multiple services
uv run stt-benchmark run --test --services deepgram,openai,assemblyai --limit 1

# View test results (no WER calculation needed for basic verification)
uv run stt-benchmark report --test
```

If the service is configured correctly, you will see transcription results. If credentials are missing or invalid, you will see error messages indicating the configuration issue.

Sources: [docs/cli.md:530-548]()

### Common Configuration Errors

| Error Pattern | Cause | Solution |
|--------------|-------|----------|
| `Service 'deepgram' not configured` | Missing API key in `.env` | Add `DEEPGRAM_API_KEY=...` to `.env` |
| `Invalid credentials` | Incorrect API key | Verify key is correct in provider dashboard |
| `Region not specified` | Missing region for AWS/Azure/Gladia | Add region variable to `.env` |
| `File not found` (Google) | Invalid path in `GOOGLE_APPLICATION_CREDENTIALS` | Use absolute path to service account JSON |
| No Gemini results | Missing `GOOGLE_API_KEY` | Add Gemini API key (different from Google Cloud STT) |
| WER command fails | Missing `ANTHROPIC_API_KEY` | Add Claude API key to `.env` |

### Testing Ground Truth and WER

To verify Gemini and Claude configuration:

```bash
# Test ground truth generation
uv run stt-benchmark ground-truth --limit 5

# Test WER calculation (requires existing ground truth)
uv run stt-benchmark wer --services deepgram --limit 5
```

Sources: [docs/cli.md:530-578]()

## Service Discovery and Selection

The benchmark system uses a service factory pattern to instantiate configured STT services. Services are selected at runtime based on the `--services` command-line argument.

```mermaid
graph TB
    CLI["CLI: run --services deepgram,openai"]
    
    EnvFile[".env file loaded into environment"]
    
    ServiceFactory["Service Factory<br/>(services.py)"]
    
    Check1{"DEEPGRAM_API_KEY<br/>present?"}
    Check2{"OPENAI_API_KEY<br/>present?"}
    
    DeepgramService["DeepgramSTTService instance"]
    OpenAIService["OpenAISTTService instance"]
    
    Error["Configuration Error:<br/>Service not configured"]
    
    CLI --> EnvFile
    CLI --> ServiceFactory
    
    ServiceFactory --> Check1
    ServiceFactory --> Check2
    
    Check1 -->|Yes| DeepgramService
    Check1 -->|No| Error
    
    Check2 -->|Yes| OpenAIService
    Check2 -->|No| Error
```

**Service Selection Patterns**:

```bash
# Run specific services (comma-separated)
uv run stt-benchmark run --services deepgram,openai,assemblyai

# Run all configured services
uv run stt-benchmark run --services all

# Only services with valid credentials in .env will be executed
```

The `--services all` option attempts to instantiate all known services, but only those with valid credentials in the `.env` file will be included in the benchmark run.

Sources: [docs/cli.md:68-82](), [README.md:156-164]()

## Configuration Best Practices

### Security

1. **Never commit `.env` to version control**
   - The `.env` file is listed in `.gitignore` by default
   - Contains sensitive API keys and credentials

2. **Use environment-specific configurations**
   ```bash
   # Development
   cp env.example .env.dev
   
   # Production benchmarks
   cp env.example .env.prod
   
   # Use specific file
   export $(cat .env.dev | xargs)
   ```

3. **Rotate API keys regularly**
   - Especially for production benchmarking environments
   - Update `.env` when keys are rotated

### Performance

1. **Configure only needed services**
   - You don't need all 20+ service credentials
   - Each API key has associated costs and rate limits
   - Start with 2-3 services for initial testing

2. **Use test database for validation**
   ```bash
   # Test new service configurations safely
   uv run stt-benchmark run --test --services new_service --limit 1
   ```

### Reproducibility

1. **Document service versions/models**
   - Some services support model selection via `--model` flag
   - Default models are defined in service factory code
   - Document which models were used for benchmark runs

2. **Keep example configurations**
   - Save working `.env` configurations for different scenarios
   - Document any non-standard endpoint URLs or regions

Sources: [docs/cli.md:530-578]()

## Related Configuration

For information about:
- Installing dependencies and project setup: See [Installation](#2.1)
- Running your first benchmark: See [Quick Start Guide](#2.3)
- Complete CLI command reference: See [CLI Commands Reference](#3)
- Service-specific details and full list: See [Supported STT Services](#9)
- Test vs production database configuration: See [Test vs Production Databases](#6.3)

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



This guide walks you through running your first STT benchmark, from downloading audio samples to viewing results. It demonstrates two workflows: a minimal TTFS-only benchmark and a complete workflow with Semantic WER evaluation.

For installation instructions, see [Installation](#2.1). For API key configuration, see [Service Configuration](#2.2). For detailed command documentation, see [CLI Commands Reference](#3).

---

## Prerequisites

Before starting, ensure you have:

1. **Installed the system** using `uv sync` (see [Installation](#2.1))
2. **Configured API keys** in `.env` file (see [Service Configuration](#2.2))

**Required API keys for complete workflow:**
- `GOOGLE_API_KEY` - For ground truth generation with Gemini
- `ANTHROPIC_API_KEY` - For Semantic WER calculation with Claude
- At least one STT service key (e.g., `DEEPGRAM_API_KEY`, `OPENAI_API_KEY`)

**Sources:** [README.md:79-94](), [docs/cli.md:503-512]()

---

## Minimal Workflow: TTFS Benchmarking Only

This workflow measures **Time To Final Segment (TTFS)** latency without accuracy evaluation. Useful for quick latency testing or when you only need performance metrics.

### Workflow Diagram: TTFS-Only Benchmark

```mermaid
sequenceDiagram
    participant User
    participant download["stt-benchmark download"]
    participant HF["HuggingFace Dataset<br/>people_speech"]
    participant DB["results.db"]
    participant Audio["stt_benchmark_data/audio/"]
    participant run["stt-benchmark run"]
    participant STT["STT Service<br/>(e.g. Deepgram)"]
    participant report["stt-benchmark report"]

    User->>download: "uv run stt-benchmark download --num-samples 100"
    download->>HF: "Fetch audio samples"
    HF-->>download: "Audio files"
    download->>Audio: "Save PCM files"
    download->>DB: "INSERT INTO samples"
    
    User->>run: "uv run stt-benchmark run --services deepgram"
    run->>DB: "SELECT * FROM samples"
    run->>Audio: "Read PCM files"
    run->>STT: "Stream audio + measure TTFS"
    STT-->>run: "Transcriptions + timing"
    run->>DB: "INSERT INTO benchmark_results"
    
    User->>report: "uv run stt-benchmark report"
    report->>DB: "SELECT from benchmark_results"
    report-->>User: "TTFS statistics table"
```

**Sources:** [README.md:58-76](), [docs/analysis.md:33-102]()

### Step 1: Download Audio Samples

```bash
uv run stt-benchmark download --num-samples 100
```

This downloads 100 audio samples from the `pipecat-ai/smart-turn-data-v3.1-train` HuggingFace dataset and stores them in `stt_benchmark_data/audio/` as 16kHz PCM files.

**What happens:**
- `DatasetDownloader` fetches samples from HuggingFace
- Files saved to `stt_benchmark_data/audio/{sample_id}.pcm`
- Metadata stored in `samples` table in `results.db`

**Verify download:**
```bash
ls stt_benchmark_data/audio/ | wc -l
# Should show 100 files
```

**Sources:** [README.md:62-63](), [docs/cli.md:24-53](), [docs/analysis.md:33-50]()

### Step 2: Run TTFS Benchmarks

```bash
uv run stt-benchmark run --services deepgram,openai
```

This measures TTFS latency for Deepgram and OpenAI on all downloaded samples.

**What happens:**
- `BenchmarkRunner` reads PCM files from `stt_benchmark_data/audio/`
- Uses `SyntheticInput` transport to play audio at real-time pace
- `Silero VAD` detects when user stops speaking
- Measures time from speech end to final `TranscriptionFrame`
- Results stored in `benchmark_results` table

**Monitor progress:**
```bash
# Check how many samples have been benchmarked
sqlite3 stt_benchmark_data/results.db \
  "SELECT service_name, COUNT(*) FROM benchmark_results GROUP BY service_name;"
```

**Sources:** [README.md:65-66](), [docs/cli.md:57-110](), [docs/analysis.md:52-102]()

### Step 3: View TTFS Results

```bash
uv run stt-benchmark report
```

**Example output:**
```
                                        Service Comparison
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┓
┃ Service    ┃        Transcripts ┃ Perfect ┃ WER Mean ┃ Pooled WER ┃ TTFS Median ┃ TTFS P95 ┃ TTFS P99 ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━┩
│ deepgram   │   100/100 (100.0%) │       - │        - │          - │       247ms │    298ms │    326ms │
│ openai     │    99/100 (99.0%)  │       - │        - │          - │       637ms │    965ms │   1655ms │
└────────────┴────────────────────┴─────────┴──────────┴────────────┴─────────────┴──────────┴──────────┘
```

**Note:** WER columns show "-" because we haven't generated ground truth or calculated WER yet.

**Sources:** [README.md:74-76](), [docs/cli.md:369-422](), [docs/analysis.md:156-175]()

---

## Complete Workflow: TTFS + Semantic WER

This workflow measures both latency (TTFS) and accuracy (Semantic WER). It includes ground truth generation and semantic comparison using Claude.

### Complete Workflow Diagram

```mermaid
graph TB
    subgraph "Step 1: Download"
        Download["stt-benchmark download"]
        DownloadOut["samples table<br/>audio/*.pcm files"]
        Download --> DownloadOut
    end
    
    subgraph "Step 2: Benchmark"
        Run["stt-benchmark run"]
        RunOut["benchmark_results table<br/>ttfb_seconds, transcription"]
        Run --> RunOut
    end
    
    subgraph "Step 3: Ground Truth"
        GT["stt-benchmark ground-truth"]
        GTOut["ground_truths table<br/>reference transcriptions"]
        GT --> GTOut
    end
    
    subgraph "Step 4: Calculate WER"
        WER["stt-benchmark wer"]
        WEROut["wer_metrics table<br/>wer, substitutions, deletions, insertions"]
        WER --> WEROut
    end
    
    subgraph "Step 5: View Results"
        Report["stt-benchmark report"]
        ReportOut["Service comparison table<br/>TTFS + WER statistics"]
        Report --> ReportOut
    end
    
    DownloadOut --> Run
    DownloadOut --> GT
    RunOut --> WER
    GTOut --> WER
    RunOut --> Report
    WEROut --> Report
    
    style DownloadOut fill:#f9f9f9
    style RunOut fill:#f9f9f9
    style GTOut fill:#f9f9f9
    style WEROut fill:#f9f9f9
    style ReportOut fill:#f9f9f9
```

**Sources:** [README.md:56-76](), [docs/analysis.md:1-13]()

### Step 1: Download Audio Samples

Same as minimal workflow:

```bash
uv run stt-benchmark download --num-samples 100
```

**Sources:** [README.md:62-63](), [docs/cli.md:24-53]()

### Step 2: Run TTFS Benchmarks

Same as minimal workflow:

```bash
uv run stt-benchmark run --services deepgram,openai
```

**Tip:** Start with a small sample count (`--limit 10`) to test your configuration before running all samples.

**Sources:** [README.md:65-66](), [docs/cli.md:57-110]()

### Step 3: Generate Ground Truth

Generate reference transcriptions using Gemini:

```bash
uv run stt-benchmark ground-truth
```

**What happens:**
- `GeminiTranscriber` sends audio to Google Gemini API
- AI-generated transcriptions stored in `ground_truths` table
- Default model: `gemini-2.0-flash-exp`

**Alternative: Generate with iteration (for later review):**
```bash
uv run stt-benchmark ground-truth iterate --samples 100
```

This saves transcriptions to a JSONL file in `stt_benchmark_data/ground_truth_runs/` for human review before importing to the database. See [ground-truth iterate & review](#3.3.1) for the review workflow.

**Verify ground truth:**
```bash
sqlite3 stt_benchmark_data/results.db \
  "SELECT COUNT(*) FROM ground_truths;"
# Should show 100
```

**Sources:** [README.md:68-69](), [docs/cli.md:114-151](), [docs/analysis.md:105-123]()

### Step 4: Calculate Semantic WER

Calculate accuracy using Claude to compare transcriptions with ground truth:

```bash
uv run stt-benchmark wer
```

**What happens:**
- `SemanticWER` calculator compares each service's transcription to ground truth
- Claude evaluates semantic differences (ignores punctuation, contractions, etc.)
- Results stored in `wer_metrics` table
- Claude reasoning traces saved in `semantic_wer_traces` table

**Calculate for specific services:**
```bash
uv run stt-benchmark wer --services deepgram,openai
```

**Verify WER calculation:**
```bash
sqlite3 stt_benchmark_data/results.db \
  "SELECT service_name, COUNT(*) FROM wer_metrics GROUP BY service_name;"
```

**Sources:** [README.md:71-72](), [docs/cli.md:319-366](), [docs/analysis.md:125-153]()

### Step 5: View Complete Results

```bash
uv run stt-benchmark report
```

**Example output with WER:**
```
                                        Service Comparison
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┓
┃ Service    ┃        Transcripts ┃ Perfect ┃ WER Mean ┃ Pooled WER ┃ TTFS Median ┃ TTFS P95 ┃ TTFS P99 ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━┩
│ deepgram   │   100/100 (100.0%) │   76.5% │    1.71% │      1.62% │       247ms │    298ms │    326ms │
│ openai     │    99/100 (99.0%)  │   75.9% │    3.24% │      3.06% │       637ms │    965ms │   1655ms │
└────────────┴────────────────────┴─────────┴──────────┴────────────┴─────────────┴──────────┴──────────┘
```

**Understanding the metrics:**
| Metric | Description |
|--------|-------------|
| **Transcripts** | Success rate: samples with non-error transcriptions |
| **Perfect** | Percentage of transcriptions with 0% WER |
| **WER Mean** | Average WER across all samples |
| **Pooled WER** | Weighted WER (total errors / total reference words) |
| **TTFS Median** | Typical latency (50th percentile) |
| **TTFS P95** | Worst-case latency for 95% of samples |
| **TTFS P99** | Worst-case latency for 99% of samples |

**Sources:** [README.md:74-76](), [docs/cli.md:369-422](), [docs/analysis.md:156-198]()

---

## Database Schema and File Layout

Understanding where data is stored helps with debugging and custom analysis.

### Database Tables Mapping

```mermaid
erDiagram
    samples ||--o{ benchmark_results : "sample_id"
    samples ||--o{ ground_truths : "sample_id"
    benchmark_results ||--o{ wer_metrics : "sample_id, service_name"
    wer_metrics ||--o| semantic_wer_traces : "sample_id, service_name"
    
    samples {
        text sample_id PK
        int dataset_index
        float duration_seconds
        text source_dataset
    }
    
    benchmark_results {
        text sample_id FK
        text service_name
        text model_name
        float ttfb_seconds
        text transcription
        text error
    }
    
    ground_truths {
        text sample_id FK
        text transcription
        text normalized_text
        text source
        text verified_by
    }
    
    wer_metrics {
        text sample_id FK
        text service_name FK
        float wer
        int substitutions
        int deletions
        int insertions
        int reference_words
        text normalized_reference
        text normalized_hypothesis
    }
    
    semantic_wer_traces {
        text sample_id FK
        text service_name FK
        text reasoning
        text model
    }
```

**Database location:** `stt_benchmark_data/results.db` (SQLite)

**Sources:** [README.md:203-220](), [docs/cli.md:517-528]()

### File System Layout

```
stt_benchmark_data/
├── audio/                          # PCM audio files (16kHz)
│   ├── {sample_id}.pcm
│   └── ...
├── ground_truth_runs/              # JSONL iteration files
│   ├── 2026-01-20_14-30-00.jsonl       # AI transcriptions
│   ├── 2026-01-20_14-30-00_notes.jsonl # Human corrections
│   └── ...
├── results.db                      # Main SQLite database
├── test_results.db                 # Test database (--test flag)
├── validation_summary.txt          # Generated by report --service
└── validation_full.csv             # Generated by report --service
```

**Sources:** [README.md:203-210](), [docs/cli.md:199-221]()

---

## CLI Command to Code Mapping

This diagram shows how CLI commands map to core system components and where results are stored.

```mermaid
graph LR
    subgraph "CLI Commands<br/>(cli/ module)"
        Download["download<br/>cli/download.py"]
        Run["run<br/>cli/run.py"]
        GT["ground-truth<br/>cli/ground_truth.py"]
        WER["wer<br/>cli/wer.py"]
        Report["report<br/>cli/report.py"]
    end
    
    subgraph "Core Components"
        DatasetDownloader["DatasetDownloader<br/>Uses huggingface_hub"]
        BenchmarkRunner["BenchmarkRunner<br/>Uses pipecat-ai"]
        GeminiTranscriber["GeminiTranscriber<br/>Uses Google Gemini API"]
        SemanticWER["SemanticWER<br/>Uses Anthropic Claude API"]
        Statistics["Statistics<br/>analysis/statistics.py"]
    end
    
    subgraph "Storage Layer<br/>(storage/ module)"
        SamplesTable["samples table"]
        BenchmarkTable["benchmark_results table"]
        GTTable["ground_truths table"]
        WERTable["wer_metrics table"]
    end
    
    Download --> DatasetDownloader
    DatasetDownloader --> SamplesTable
    
    Run --> BenchmarkRunner
    BenchmarkRunner --> BenchmarkTable
    
    GT --> GeminiTranscriber
    GeminiTranscriber --> GTTable
    
    WER --> SemanticWER
    SemanticWER --> WERTable
    
    Report --> Statistics
    Statistics --> BenchmarkTable
    Statistics --> WERTable
    
    style Download fill:#f9f9f9
    style Run fill:#f9f9f9
    style GT fill:#f9f9f9
    style WER fill:#f9f9f9
    style Report fill:#f9f9f9
```

**Sources:** [README.md:151-220](), Analysis of project structure

---

## Common Usage Patterns

### Quick Test with Small Sample

Test your configuration before running a full benchmark:

```bash
# Download 10 samples
uv run stt-benchmark download --num-samples 10

# Test one service
uv run stt-benchmark run --services deepgram --limit 10

# Generate ground truth
uv run stt-benchmark ground-truth --limit 10

# Calculate WER
uv run stt-benchmark wer --services deepgram

# View results
uv run stt-benchmark report
```

**Sources:** [docs/analysis.md:55-60]()

### Benchmark Multiple Services

```bash
# Download once
uv run stt-benchmark download --num-samples 100

# Run multiple services
uv run stt-benchmark run --services deepgram,openai,assemblyai

# Generate ground truth once
uv run stt-benchmark ground-truth

# Calculate WER for all
uv run stt-benchmark wer

# Compare all services
uv run stt-benchmark report
```

**Sources:** [docs/analysis.md:61-72]()

### Detailed Service Analysis

Get detailed statistics and worst samples for a specific service:

```bash
# Detailed report with CSV export
uv run stt-benchmark report --service deepgram

# Show 10 samples with highest WER
uv run stt-benchmark report --service deepgram --errors 10
```

**Output files:**
- `stt_benchmark_data/validation_summary.txt` - Statistics and outliers
- `stt_benchmark_data/validation_full.csv` - Per-sample data

**Sources:** [docs/cli.md:389-404](), [docs/analysis.md:176-198]()

### Using Test Database

Test new service configurations without affecting production data:

```bash
# Run benchmark in test mode
uv run stt-benchmark run --test --services deepgram --limit 10

# View test results (no WER without ground truth)
uv run stt-benchmark report --test

# To get WER in test mode, import ground truth to test database:
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl --test

uv run stt-benchmark wer --test
uv run stt-benchmark report --test
```

**Note:** Test database (`test_results.db`) is completely separate from main database (`results.db`). Ground truth must be imported separately.

**Sources:** [docs/cli.md:517-576]()

---

## Interpreting TTFS Results

TTFS (Time To Final Segment) is measured from when the user stops speaking to when the final transcription arrives.

### TTFS Quality Guidelines

| TTFS Range | Assessment | Use Case |
|------------|------------|----------|
| < 300ms | Excellent | Real-time voice agents, low-latency applications |
| 300-500ms | Good | Most conversational AI applications |
| 500-800ms | Fair | Acceptable for some use cases, noticeable delay |
| > 800ms | Poor | May disrupt conversational flow |

### Why P95 Matters More Than Median

For production voice agents, **P95 latency is more important than median**. Even if 95% of responses are fast, the remaining 5% with high latency can break conversational flow and frustrate users.

**Example:**
```
Service A: Median=250ms, P95=300ms  ✓ Consistent performance
Service B: Median=240ms, P95=1500ms ✗ Unreliable despite good median
```

**Sources:** [README.md:32-35](), [docs/analysis.md:238-248]()

---

## Interpreting Semantic WER Results

Semantic WER measures transcription errors that would impact an LLM agent's understanding.

### WER Quality Guidelines

| WER Range | Assessment | Description |
|-----------|------------|-------------|
| < 3% | Excellent | Minimal errors, production-ready |
| 3-5% | Good | Occasional errors, acceptable for most applications |
| 5-10% | Fair | Some accuracy issues, review use case |
| > 10% | Poor | Significant errors, may need different service |

### What Counts as Errors vs What's Ignored

**Counted as errors (semantic differences):**
- Word substitutions changing meaning
- Missing or hallucinated words
- Wrong names, numbers, negations
- Factual errors

**Ignored (not semantic errors):**
- Punctuation and capitalization
- Contractions ("don't" vs "do not")
- Singular/plural variations
- Filler words ("um", "uh")
- Number format ("3" vs "three")

**Sources:** [README.md:129-143](), [docs/cli.md:352-366](), [docs/analysis.md:249-263]()

---

## Next Steps

After completing your first benchmark:

1. **Improve ground truth quality** - See [Ground Truth Quality Assurance](#6.2) for human review workflow
2. **Run larger benchmarks** - Use 500+ samples for statistical significance
3. **Benchmark more services** - Compare all 20+ supported STT services
4. **Generate reports** - Create detailed analysis with `--service` and `--errors` flags
5. **Use TTFS in Pipecat** - Configure `ttfs_p99_latency` in your voice agents (see [Pipecat Integration](#4.3))

**For comprehensive workflows and best practices**, see:
- [Complete Benchmarking Workflow](#6.1)
- [Ground Truth Quality Assurance](#6.2)
- [Understanding Reports](#7.1)

**Sources:** [docs/analysis.md:199-397]()

---

# Page: CLI Commands Reference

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

# Page: download

# download

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)
- [src/stt_benchmark/cli/download.py](src/stt_benchmark/cli/download.py)

</details>



This page documents the `download` CLI command, which retrieves audio samples from the HuggingFace People's Speech dataset and prepares them for benchmarking. For information about running benchmarks on downloaded samples, see [run](#3.2). For the complete benchmarking workflow, see [Complete Benchmarking Workflow](#6.1).

---

## Purpose and Scope

The `download` command is the first step in the STT benchmarking pipeline. It performs three core functions:

1. **Fetches audio samples** from the `pipecat-ai/smart-turn-data-v3.1-train` HuggingFace dataset
2. **Converts audio** to 16kHz PCM WAV format (required by STT services)
3. **Registers samples** in the SQLite database with metadata (duration, dataset index, file paths)

The downloaded samples are stored locally and reused across all subsequent benchmark runs, ground truth generation, and WER calculations. This command only needs to be run once unless you need additional samples.

Sources: [src/stt_benchmark/cli/download.py:37-41]()

---

## Command Syntax

```bash
uv run stt-benchmark download [OPTIONS]
```

The command downloads samples to `stt_benchmark_data/audio/` and registers them in `stt_benchmark_data/results.db` by default. Configuration can be customized via the `.env` file (see [Service Configuration](#2.2)).

Sources: [src/stt_benchmark/cli/download.py:16-36]()

---

## Options Reference

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--num-samples` | `-n` | INT | 100 | Number of audio samples to download |
| `--seed` | `-s` | INT | 42 | Random seed for reproducible sample selection |
| `--offset` | `-o` | INT | 0 | Number of samples to skip before starting (for incremental downloads) |

### Option Details

**`--num-samples`**: Controls how many samples to download. Recommendations:
- **50-100 samples**: Quick testing and validation
- **500-1000 samples**: Production-quality benchmarks with statistical significance
- **1000+ samples**: Comprehensive analysis with duration-based breakdowns

**`--seed`**: Ensures reproducible sample selection. Using the same seed across different runs produces identical sample sets, enabling consistent benchmark comparisons over time.

**`--offset`**: Enables incremental downloads without re-downloading existing samples. For example, `--offset 100 --num-samples 100` downloads samples 101-200 from the dataset.

Sources: [src/stt_benchmark/cli/download.py:17-35](), [docs/cli.md:33-41]()

---

## Execution Flow

The following diagram shows the end-to-end execution flow when the `download` command runs:

```mermaid
graph TB
    CLI["CLI Entry Point<br/>download()"]
    Config["get_config()<br/>Load configuration"]
    Downloader["DatasetDownloader<br/>Orchestrates download"]
    
    subgraph "Download Pipeline"
        LoadDataset["load_dataset()<br/>Stream from HuggingFace"]
        SelectSamples["Select samples<br/>Apply seed + offset"]
        ConvertAudio["Convert to 16kHz PCM<br/>librosa.resample()"]
        SaveFiles["Save WAV files<br/>audio_dir/{sample_id}.wav"]
        RegisterDB["Register in database<br/>samples table"]
    end
    
    Progress["Progress Bar<br/>rich.Progress"]
    Output["Console Output<br/>Duration distribution"]
    
    CLI --> Config
    CLI --> Downloader
    Downloader --> LoadDataset
    LoadDataset --> SelectSamples
    SelectSamples --> ConvertAudio
    ConvertAudio --> SaveFiles
    SaveFiles --> RegisterDB
    
    Downloader -.->|Updates| Progress
    RegisterDB --> Output
```

**Execution Details:**

1. **Configuration Loading** [src/stt_benchmark/cli/download.py:42](): Retrieves `dataset_name` and `audio_dir` from system configuration
2. **Dataset Streaming** [src/stt_benchmark/dataset/downloader.py](): Connects to HuggingFace dataset using `datasets.load_dataset()` in streaming mode
3. **Sample Selection**: Applies random seed and offset to deterministically select samples
4. **Audio Conversion**: Resamples audio to 16kHz PCM format using librosa
5. **File Storage**: Writes `.wav` files to `{audio_dir}/{sample_id}.wav`
6. **Database Registration**: Inserts sample metadata into the `samples` table

The process uses a progress callback [src/stt_benchmark/cli/download.py:67-68]() to update the Rich progress bar during execution.

Sources: [src/stt_benchmark/cli/download.py:51-72](), [src/stt_benchmark/dataset/downloader.py]()

---

## Data Storage Architecture

This diagram illustrates where downloaded data is stored and how it's referenced:

```mermaid
graph TB
    subgraph "HuggingFace Dataset"
        Dataset["pipecat-ai/smart-turn-data-v3.1-train<br/>Streaming access"]
    end
    
    subgraph "Local Filesystem"
        AudioDir["stt_benchmark_data/audio/<br/>WAV files"]
        AudioFile1["<sample_id>.wav<br/>16kHz PCM format"]
        AudioFile2["<sample_id>.wav<br/>16kHz PCM format"]
        AudioFileN["..."]
        
        AudioDir --> AudioFile1
        AudioDir --> AudioFile2
        AudioDir --> AudioFileN
    end
    
    subgraph "SQLite Database"
        DB["results.db"]
        SamplesTable["samples table"]
        
        DB --> SamplesTable
    end
    
    subgraph "Sample Record Fields"
        SampleID["sample_id (PK)<br/>UUID"]
        DatasetIndex["dataset_index<br/>Source position"]
        Duration["duration_seconds<br/>Audio length"]
        AudioPath["audio_file_path<br/>Relative path"]
        
        SamplesTable --> SampleID
        SamplesTable --> DatasetIndex
        SamplesTable --> Duration
        SamplesTable --> AudioPath
    end
    
    Dataset -->|Downloads| AudioDir
    AudioDir -.->|Referenced by| AudioPath
```

**Storage Details:**

- **Audio Files**: Stored as individual `.wav` files in `stt_benchmark_data/audio/`
  - Format: 16kHz, mono PCM
  - Naming: `{sample_id}.wav` (UUID-based)
  - Accessible by all benchmark commands
  
- **Database Records**: Metadata stored in `samples` table
  - Primary key: `sample_id` (UUID)
  - Foreign key reference for `benchmark_results`, `ground_truths`, and `wer_metrics` tables
  - Contains audio duration and original dataset index

The audio files are stored once and referenced by multiple database tables (benchmark results, ground truth, WER metrics). This design avoids data duplication and enables efficient re-processing without re-downloading.

Sources: [src/stt_benchmark/cli/download.py:70](), [src/stt_benchmark/storage/database.py]()

---

## Component Interaction

```mermaid
graph LR
    subgraph "CLI Layer"
        DownloadCmd["download()<br/>src/stt_benchmark/cli/download.py"]
    end
    
    subgraph "Core Components"
        ConfigMgr["get_config()<br/>src/stt_benchmark/config.py"]
        Downloader["DatasetDownloader<br/>src/stt_benchmark/dataset/downloader.py"]
    end
    
    subgraph "Storage Layer"
        Database["Database<br/>src/stt_benchmark/storage/database.py"]
        AudioStorage["Filesystem<br/>stt_benchmark_data/audio/"]
    end
    
    subgraph "External Services"
        HuggingFace["HuggingFace Hub<br/>datasets.load_dataset()"]
    end
    
    DownloadCmd --> ConfigMgr
    DownloadCmd --> Downloader
    Downloader --> Database
    Downloader --> AudioStorage
    Downloader --> HuggingFace
    
    ConfigMgr -.->|Provides paths| Downloader
```

**Component Responsibilities:**

- **`download()` CLI Handler** [src/stt_benchmark/cli/download.py:16-93](): Parses arguments, initializes progress bar, orchestrates execution
- **`get_config()`** [src/stt_benchmark/config.py](): Provides `dataset_name`, `audio_dir`, and database path
- **`DatasetDownloader`** [src/stt_benchmark/dataset/downloader.py](): Core download logic, audio conversion, database registration
- **`Database`** [src/stt_benchmark/storage/database.py](): Handles SQLite operations for sample registration
- **HuggingFace Datasets**: External library for streaming dataset access

Sources: [src/stt_benchmark/cli/download.py:9-10](), [src/stt_benchmark/cli/download.py:52-56]()

---

## Usage Examples

### Basic Download

Download 100 samples (default):

```bash
uv run stt-benchmark download
```

Output:
```
STT Benchmark - Download Dataset

Dataset: pipecat-ai/smart-turn-data-v3.1-train
Samples: 100
Seed: 42
Offset: 0
Output: stt_benchmark_data/audio

Downloading... ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100/100

✓ Downloaded 100 samples
```

### Specify Number of Samples

Download 500 samples for production benchmarking:

```bash
uv run stt-benchmark download --num-samples 500
```

### Incremental Download

Add 100 more samples without re-downloading existing ones:

```bash
# First download
uv run stt-benchmark download --num-samples 100

# Later: add 100 more (samples 101-200)
uv run stt-benchmark download --num-samples 100 --offset 100
```

### Custom Seed for Different Sample Set

Use a different random seed to get a different set of samples:

```bash
uv run stt-benchmark download --num-samples 100 --seed 123
```

This is useful when comparing benchmark results across different sample sets to validate consistency.

Sources: [docs/cli.md:44-53](), [docs/analysis.md:33-49]()

---

## Duration Distribution Analysis

After downloading, the command displays a duration distribution histogram [src/stt_benchmark/cli/download.py:76-88]():

```
Duration Distribution:
  0-2s:     18 samples
  2-5s:     45 samples
  5-10s:    32 samples
  10s+:      5 samples
```

**Why This Matters:**

- **TTFS Accuracy**: Longer samples provide more realistic TTFS measurements (see [How TTFS is Measured](#4.1))
- **WER Statistics**: Longer samples have more words, affecting pooled WER calculations
- **Service Behavior**: Some STT services perform differently on short vs. long audio
- **Coverage**: A diverse duration mix ensures benchmarks reflect real-world usage

The ideal distribution depends on your use case:
- **Voice assistants**: Prioritize 0-5s samples (short queries)
- **Meeting transcription**: Prioritize 5-10s+ samples (longer utterances)
- **General purpose**: Use the default distribution from the dataset

Sources: [src/stt_benchmark/cli/download.py:76-88](), [docs/cli.md:42-44]()

---

## Verifying Downloaded Samples

After downloading, verify the results:

### Check Sample Count

```bash
sqlite3 stt_benchmark_data/results.db "SELECT COUNT(*) FROM samples;"
```

### List Sample Files

```bash
ls -lh stt_benchmark_data/audio/ | head -10
```

Expected output:
```
-rw-r--r-- 1 user staff  45K Jan 20 14:30 a1b2c3d4.wav
-rw-r--r-- 1 user staff  67K Jan 20 14:30 e5f6g7h8.wav
...
```

### Inspect Sample Metadata

```bash
sqlite3 stt_benchmark_data/results.db \
  "SELECT sample_id, dataset_index, duration_seconds 
   FROM samples 
   LIMIT 5;"
```

### Play Sample Audio (macOS)

```bash
afplay stt_benchmark_data/audio/<sample_id>.wav
```

Or use `ffplay` (cross-platform):

```bash
ffplay -nodisp -autoexit stt_benchmark_data/audio/<sample_id>.wav
```

Sources: [docs/analysis.md:46-49](), [docs/cli.md:226-227]()

---

## Database Schema Impact

The `download` command populates the `samples` table, which serves as the foundation for all other tables:

```mermaid
erDiagram
    samples ||--o{ benchmark_results : "references"
    samples ||--o{ ground_truths : "references"
    samples ||--o{ wer_metrics : "references"
    
    samples {
        string sample_id PK
        int dataset_index
        float duration_seconds
        string audio_file_path
        timestamp created_at
    }
```

All subsequent operations (`run`, `ground-truth`, `wer`) reference samples via foreign keys. This ensures:
- **Data Integrity**: Benchmark results cannot reference non-existent samples
- **Reusability**: Same samples used across multiple services and iterations
- **Auditability**: Sample metadata preserved for reproducibility

For detailed schema documentation, see [Database Schema](#8.1).

Sources: [src/stt_benchmark/storage/database.py]()

---

## Next Steps

After downloading samples:

1. **Run Benchmarks**: Use `stt-benchmark run` to measure TTFS across STT services (see [run](#3.2))
2. **Generate Ground Truth**: Use `stt-benchmark ground-truth` to create reference transcriptions (see [ground-truth](#3.3))
3. **Complete Workflow**: Follow the end-to-end workflow (see [Complete Benchmarking Workflow](#6.1))

Sources: [docs/analysis.md:1-13]()

---

## Troubleshooting

### "Failed to connect to HuggingFace"

**Cause**: Network issues or HuggingFace Hub downtime

**Solution**: 
- Verify internet connectivity
- Check HuggingFace status at https://status.huggingface.co
- Retry with exponential backoff

### "Audio conversion failed"

**Cause**: Corrupted audio file in dataset

**Solution**: 
- Use `--offset` to skip the problematic sample
- Report issue to dataset maintainers

### "Database locked"

**Cause**: Another process has an open connection to `results.db`

**Solution**: 
- Close any active `sqlite3` sessions
- Ensure no other `stt-benchmark` commands are running
- If persistent, restart terminal

### "Permission denied" writing to audio directory

**Cause**: Insufficient filesystem permissions

**Solution**:
```bash
mkdir -p stt_benchmark_data/audio
chmod -R u+w stt_benchmark_data/
```

Sources: [docs/analysis.md:269-300]()

---

# Page: run

# run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)
- [src/stt_benchmark/cli/benchmark.py](src/stt_benchmark/cli/benchmark.py)

</details>



The `run` command executes STT benchmarks on downloaded audio samples, measuring TTFS (Time To Final Segment) latency and capturing transcriptions for subsequent WER evaluation. This command is the core benchmarking operation of the system, testing one or more STT services against the audio dataset and storing results in the database.

For information about generating ground truth transcriptions, see [ground-truth](#3.3). For calculating accuracy metrics on benchmark results, see [wer](#3.4). For viewing benchmark results, see [report](#3.5).

---

## Overview and Purpose

The `run` command performs the following operations:

1. **Validates and loads configured STT services** from the service registry
2. **Retrieves audio samples** from the database (downloaded via `download` command)
3. **For each service**, executes benchmarks using the `BenchmarkRunner` pipeline
4. **Measures TTFS latency** from when the user stops speaking to when the final transcription segment arrives
5. **Captures full transcription text** for later WER calculation
6. **Stores results** in the `benchmark_results` table with timing metrics and transcriptions
7. **Displays summary statistics** showing median and P95 TTFS for each service

The command supports both production benchmarking (default database) and isolated testing (test database) to enable safe experimentation without affecting production data.

**Sources:** [src/stt_benchmark/cli/benchmark.py:1-217](), [docs/cli.md:57-111](), [docs/analysis.md:53-102]()

---

## Command Syntax and Options

```bash
uv run stt-benchmark run [OPTIONS]
```

### Options Table

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-s, --services` | TEXT | `all` | Services to benchmark (comma-separated or `all`) |
| `-n, --limit` | INT | - | Limit number of samples to benchmark |
| `-m, --model` | TEXT | - | Model name override (service-specific) |
| `--skip-existing` / `--no-skip-existing` | BOOL | `True` | Skip samples that already have results |
| `-v, --vad-stop-secs` | FLOAT | `0.2` | VAD silence duration to trigger stop (seconds) |
| `-t, --test` | BOOL | `False` | Use separate test database (`test_results.db`) |

**Sources:** [src/stt_benchmark/cli/benchmark.py:30-66](), [docs/cli.md:66-75]()

---

## Execution Flow

### Main Execution Sequence

```mermaid
flowchart TD
    Start["run_benchmark() entry point"] --> ParseServices["parse_services(services)<br/>Validate service names"]
    ParseServices --> CheckServices{"Services<br/>available?"}
    CheckServices -->|No| DisplayError["Display error:<br/>No services configured"] --> Exit1[Exit 1]
    CheckServices -->|Yes| DisplayConfig["Display configuration:<br/>services, limit, model, VAD"]
    
    DisplayConfig --> InitDB["Database.initialize()<br/>db_path = test_results.db if --test"]
    
    InitDB --> TestMode{"test flag<br/>enabled?"}
    TestMode -->|Yes| CopySamples["db.copy_samples_from()<br/>Copy from results.db"] --> GetSamples
    TestMode -->|No| GetSamples["db.get_all_samples()"]
    
    GetSamples --> CheckSamples{"Samples<br/>exist?"}
    CheckSamples -->|No| DisplayNoSamples["Display error:<br/>Run download first"] --> Exit2[Exit]
    CheckSamples -->|Yes| ApplyLimit{"limit<br/>specified?"}
    
    ApplyLimit -->|Yes| LimitSamples["samples = samples[:limit]"] --> CreateRun
    ApplyLimit -->|No| CreateRun["Create BenchmarkRun record<br/>db.insert_run()"]
    
    CreateRun --> CreateRunner["BenchmarkRunner(vad_stop_secs)"]
    CreateRunner --> LoopStart["For each service in service_list"]
    
    LoopStart --> CheckSkip{"skip_existing?"}
    CheckSkip -->|Yes| GetPending["db.get_samples_without_results()"] --> ProcessSamples
    CheckSkip -->|No| UseAll["pending = samples"] --> ProcessSamples
    
    ProcessSamples{"pending<br/>samples?"}
    ProcessSamples -->|No| ShowSkipped["Display: Already benchmarked<br/>Compute stats from existing"] --> NextService
    ProcessSamples -->|Yes| RunBenchmark["runner.benchmark_batch()<br/>with progress callback"]
    
    RunBenchmark --> SaveResults["db.insert_results_batch()"]
    SaveResults --> ComputeStats["compute_statistics()<br/>all results for service"]
    ComputeStats --> DisplayStats["Display:<br/>Completed, Errors, Mean/P95 TTFS"]
    DisplayStats --> NextService{More services?}
    
    NextService -->|Yes| LoopStart
    NextService -->|No| MarkComplete["db.update_run_completed()"]
    
    MarkComplete --> PrintSummary["format_statistics_table()<br/>Display summary for all services"]
    PrintSummary --> CloseDB["db.close()"]
    CloseDB --> End[Exit]
    
    style ParseServices fill:#f9f9f9
    style InitDB fill:#f9f9f9
    style CreateRunner fill:#f9f9f9
    style RunBenchmark fill:#f9f9f9
    style SaveResults fill:#f9f9f9
```

**Diagram: run Command Execution Flow**

This diagram shows the complete execution path from command invocation through database initialization, service iteration, benchmarking, and result storage.

**Sources:** [src/stt_benchmark/cli/benchmark.py:95-216]()

---

## Service Selection and Validation

### Service Parsing and Validation

The command uses `parse_services_arg()` from the service registry to convert the `--services` argument into a list of `ServiceName` enum values.

| Input Format | Behavior | Example |
|--------------|----------|---------|
| `all` | Returns all services with configured API keys | `--services all` |
| Single service | Returns that service if configured | `--services deepgram` |
| Comma-separated | Returns multiple services if configured | `--services deepgram,openai,groq` |

**Validation logic:**
- Service names must exist in the `STT_SERVICES` registry [src/stt_benchmark/services/__init__.py]()
- Each service must have its required API key environment variable set
- Invalid service names trigger an error and exit with code 1

**Sources:** [src/stt_benchmark/cli/benchmark.py:21-27](), [src/stt_benchmark/services/__init__.py]()

### Available Services

The command displays available services from the service registry. As of the codebase version, 20+ STT providers are supported via the pipecat-ai framework abstraction layer, including:

- assemblyai, aws, azure, cartesia, deepgram, elevenlabs, fal
- gladia, google, gradium, groq, nvidia, openai, sambanova
- sarvam, soniox, speechmatics, whisper, and others

**Sources:** [docs/cli.md:77-82](), [src/stt_benchmark/services/__init__.py]()

---

## BenchmarkRunner Pipeline

### BenchmarkRunner Component Architecture

```mermaid
graph TB
    subgraph "BenchmarkRunner Pipeline"
        Runner["BenchmarkRunner"]
        Factory["create_stt_service_with_metrics()<br/>services.py factory"]
        
        subgraph "Pipecat Pipeline Components"
            SynthInput["SyntheticInputTransport<br/>Audio playback simulation"]
            VAD["SileroVADAnalyzer<br/>Speech boundary detection"]
            STTService["STT Service Instance<br/>(Deepgram, OpenAI, etc.)"]
            MetricsObs["MetricsCollector<br/>Observer for timing"]
            TranscriptObs["TranscriptionCollector<br/>Observer for text"]
        end
        
        BenchResult["BenchmarkResult<br/>sample_id, service_name,<br/>ttfb_seconds, transcription"]
    end
    
    subgraph "Database Storage"
        BenchTable[("benchmark_results table")]
    end
    
    subgraph "Audio Files"
        PCMAudio["16kHz PCM audio files<br/>stt_benchmark_data/audio/"]
    end
    
    Runner --> Factory
    Factory --> SynthInput
    Factory --> VAD
    Factory --> STTService
    Factory --> MetricsObs
    Factory --> TranscriptObs
    
    PCMAudio --> SynthInput
    SynthInput --> VAD
    SynthInput --> STTService
    
    VAD -.->|"stop_secs event"| MetricsObs
    STTService -.->|"transcript segments"| TranscriptObs
    STTService -.->|"MetricsFrame"| MetricsObs
    
    MetricsObs --> BenchResult
    TranscriptObs --> BenchResult
    
    BenchResult --> BenchTable
```

**Diagram: BenchmarkRunner Component Integration**

This diagram illustrates how `BenchmarkRunner` orchestrates the pipecat pipeline, using observers to capture metrics and transcriptions that populate `BenchmarkResult` objects.

**Sources:** [src/stt_benchmark/pipeline/benchmark_runner.py](), [docs/cli.md:73-76]()

---

## TTFS Measurement Methodology

### How TTFS is Calculated

TTFS (Time To Final Segment) measures the latency from when a user **actually stops speaking** to when the **final transcription segment** arrives. This differs from simple request/response latency because it accounts for the VAD (Voice Activity Detection) stop delay.

**Calculation formula:**
```
TTFS = final_segment_timestamp - (speech_end_timestamp - vad_stop_secs)
```

**Components:**
- `speech_end_timestamp`: When the `SileroVADAnalyzer` detects silence (stop event)
- `vad_stop_secs`: Configurable silence duration threshold (default 0.2s)
- `final_segment_timestamp`: When the last transcription segment is received from the STT service

The `MetricsCollector` observer captures the `MetricsFrame` events from the STT service, which contain the TTFS measurement calculated by the pipecat framework.

**Sources:** [src/stt_benchmark/cli/benchmark.py:56-59](), [docs/analysis.md:73-76]()

### VAD Stop Seconds Configuration

The `--vad-stop-secs` parameter controls how long the VAD waits before concluding that speech has ended:

| Value | Behavior | Use Case |
|-------|----------|----------|
| `0.2` (default) | Standard sensitivity | Balanced latency measurement |
| `< 0.2` | Faster detection | May cut off slow speakers |
| `> 0.2` | More conservative | Better for speakers with pauses |

**Sources:** [src/stt_benchmark/cli/benchmark.py:55-59](), [docs/cli.md:102-103]()

---

## Database Operations

### Database Schema Interactions

```mermaid
graph LR
    subgraph "Input Data"
        Samples[("samples table<br/>sample_id, audio_path,<br/>duration_seconds")]
    end
    
    subgraph "run Command Flow"
        GetSamples["db.get_all_samples()"]
        CheckExisting["db.get_samples_without_results()<br/>(if skip_existing)"]
        InsertRun["db.insert_run()<br/>BenchmarkRun record"]
        InsertResults["db.insert_results_batch()<br/>BenchmarkResult[]"]
        GetResults["db.get_results_for_service()"]
        UpdateRun["db.update_run_completed()"]
    end
    
    subgraph "Output Data"
        RunsTable[("benchmark_runs table<br/>run_id, timestamp,<br/>services, completed")]
        ResultsTable[("benchmark_results table<br/>sample_id, service_name,<br/>ttfb_seconds, transcription,<br/>error, timestamp")]
    end
    
    Samples --> GetSamples
    Samples --> CheckExisting
    
    GetSamples --> InsertRun
    InsertRun --> RunsTable
    
    CheckExisting --> InsertResults
    InsertResults --> ResultsTable
    
    ResultsTable --> GetResults
    GetResults --> UpdateRun
    UpdateRun --> RunsTable
```

**Diagram: Database Operations Flow**

This diagram maps the database operations performed by the `run` command to the specific database tables and methods.

**Sources:** [src/stt_benchmark/storage/database.py](), [src/stt_benchmark/cli/benchmark.py:102-214]()

### Key Database Methods

| Method | Purpose | Called When |
|--------|---------|-------------|
| `db.initialize()` | Create schema, open connection | Command startup [line 103]() |
| `db.copy_samples_from()` | Copy samples from main DB | Test mode enabled [lines 106-110]() |
| `db.get_all_samples()` | Retrieve all audio samples | After DB initialization [line 113]() |
| `db.get_samples_without_results()` | Filter unprocessed samples | `skip_existing=True` [line 142]() |
| `db.insert_run()` | Create benchmark run record | Before benchmarking [line 129]() |
| `db.insert_results_batch()` | Store benchmark results | After batch completion [line 184]() |
| `db.get_results_for_service()` | Retrieve service results | Statistics calculation [lines 150, 195]() |
| `db.update_run_completed()` | Mark run as finished | After all services [line 207]() |

**Sources:** [src/stt_benchmark/cli/benchmark.py:95-214](), [src/stt_benchmark/storage/database.py]()

---

## Progress Tracking and Error Handling

### Progress Visualization

The command uses the `rich` library's `Progress` widget to display real-time progress:

```
Benchmarking deepgram...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 247/500 49:23
```

The progress callback is invoked after each sample completes:

[src/stt_benchmark/cli/benchmark.py:171-172]()
```python
def callback(current, total, sample_id):
    progress.update(task, completed=current)
```

**Sources:** [src/stt_benchmark/cli/benchmark.py:159-181]()

### Error Handling Strategy

**Service-level errors:**
- Wrapped in try/except block [lines 139-204]()
- Error printed to console, command continues with next service
- Partial results still saved and statistics computed

**Sample-level errors:**
- Handled inside `BenchmarkRunner.benchmark_batch()`
- Results with errors have `error` field populated
- Error count displayed after service completes [lines 188-192]()

**Example error display:**
```
Benchmarking deepgram...
  Completed: 485
  Errors: 15
  Mean TTFB: 0.257s
```

**Sources:** [src/stt_benchmark/cli/benchmark.py:186-204]()

---

## Test vs Production Mode

### Database Isolation

The `--test` flag enables isolated testing using a separate database:

| Mode | Database Path | Purpose |
|------|--------------|---------|
| Production (default) | `stt_benchmark_data/results.db` | Real benchmark data |
| Test (`--test`) | `stt_benchmark_data/test_results.db` | Safe experimentation |

**Test mode behavior:**

1. **Database creation**: Initializes `test_results.db` if it doesn't exist [lines 97-100]()
2. **Sample copying**: Automatically copies samples from production database [lines 106-110]()
3. **Isolated results**: Benchmark results stored only in test database
4. **Independent ground truth**: Ground truth must be imported separately (not shared with production)

**Sources:** [src/stt_benchmark/cli/benchmark.py:61-110](), [docs/cli.md:532-578]()

### Sample Copying Mechanism

```mermaid
sequenceDiagram
    participant CLI as run command
    participant TestDB as test_results.db
    participant MainDB as results.db
    
    CLI->>TestDB: initialize(db_path=test_results.db)
    TestDB->>TestDB: Create schema (samples, benchmark_results, etc.)
    
    CLI->>TestDB: copy_samples_from(main_db_path)
    TestDB->>MainDB: SELECT * FROM samples
    MainDB-->>TestDB: Sample records
    TestDB->>TestDB: INSERT OR IGNORE INTO samples
    TestDB-->>CLI: copied_count
    
    Note over CLI,TestDB: Samples now available in test DB<br/>but no ground truth copied
```

**Diagram: Test Database Sample Copying**

When `--test` is used, samples are copied from the production database to enable testing without re-downloading audio. However, ground truth transcriptions are **not** copied and must be imported separately.

**Sources:** [src/stt_benchmark/cli/benchmark.py:106-110](), [src/stt_benchmark/storage/database.py]()

---

## Skip Existing Logic

### How `--skip-existing` Works

When `skip_existing=True` (default), the command queries for samples that don't have results for the specific service and model:

[src/stt_benchmark/cli/benchmark.py:141-145]()
```python
if skip_existing:
    pending = await db.get_samples_without_results(service_name, model)
    pending = [s for s in pending if s in samples]
else:
    pending = samples
```

**Database query logic:**
```sql
-- Conceptual SQL performed by get_samples_without_results()
SELECT s.* FROM samples s
WHERE NOT EXISTS (
    SELECT 1 FROM benchmark_results br
    WHERE br.sample_id = s.sample_id
    AND br.service_name = ?
    AND (br.model = ? OR ? IS NULL)
)
```

This allows:
- **Incremental benchmarking**: Add new services without re-running existing ones
- **Resume after errors**: Re-run command to fill in gaps from failed samples
- **Force re-benchmark**: Use `--no-skip-existing` to override

**Sources:** [src/stt_benchmark/cli/benchmark.py:50-54, 141-155](), [src/stt_benchmark/storage/database.py]()

---

## Statistics Computation

### Post-Benchmark Statistics

After each service completes, the command computes statistics from all results (including previous runs):

[src/stt_benchmark/cli/benchmark.py:195-200]()
```python
all_results = await db.get_results_for_service(service_name, model)
stats = compute_statistics(all_results)
if stats:
    all_stats.append(stats)
    console.print(f"  Mean TTFB: {stats.ttfb_mean:.3f}s")
    console.print(f"  P95 TTFB:  {stats.ttfb_p95:.3f}s")
```

**Computed metrics:**
- `ttfb_mean`: Average TTFS across all samples
- `ttfb_median`: Median TTFS (50th percentile)
- `ttfb_p95`: 95th percentile TTFS
- `ttfb_p99`: 99th percentile TTFS
- Success rate: `successful / total`

**Sources:** [src/stt_benchmark/cli/benchmark.py:195-200](), [src/stt_benchmark/analysis/statistics.py]()

### Summary Table Display

After all services complete, a summary table is displayed using `format_statistics_table()`:

```
                           Service Statistics
┏━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┓
┃ Service    ┃ Samples    ┃ TTFS Median ┃ TTFS P95 ┃ TTFS P99 ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━┩
│ deepgram   │ 500/500    │       257ms │    309ms │    386ms │
│ openai     │ 498/500    │       412ms │    627ms │    891ms │
└────────────┴────────────┴─────────────┴──────────┴──────────┘
```

**Sources:** [src/stt_benchmark/cli/benchmark.py:209-212](), [src/stt_benchmark/analysis/statistics.py]()

---

## Common Usage Examples

### Basic Benchmarking

```bash
# Benchmark specific services
uv run stt-benchmark run --services deepgram,openai

# Benchmark all configured services
uv run stt-benchmark run --services all

# Quick test with limited samples
uv run stt-benchmark run --services deepgram --limit 10
```

### Advanced Options

```bash
# Override model for a service
uv run stt-benchmark run --services deepgram --model nova-3

# Re-benchmark existing samples (force)
uv run stt-benchmark run --services deepgram --no-skip-existing

# Adjust VAD sensitivity
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.3

# Combined options
uv run stt-benchmark run --services deepgram,openai --limit 100 --vad-stop-secs 0.25
```

### Test Mode Usage

```bash
# Test service configuration without affecting production data
uv run stt-benchmark run --test --services deepgram --limit 1 --no-skip-existing

# Test multiple services
uv run stt-benchmark run --test --services deepgram,openai,groq --limit 10

# View test results
uv run stt-benchmark report --test
```

**Sources:** [docs/cli.md:84-110](), [docs/cli.md:535-548]()

---

## Integration with Other Commands

### Workflow Context

```mermaid
graph LR
    Download["download command<br/>Acquire audio samples"] --> Run["run command<br/>Benchmark STT services"]
    Run --> GroundTruth["ground-truth command<br/>Generate references"]
    GroundTruth --> WER["wer command<br/>Calculate accuracy"]
    WER --> Report["report command<br/>View results"]
    
    Run -.->|"Optional: verify"| Export["export command<br/>Provider verification"]
    
    style Run fill:#f9f9f9
```

**Diagram: run Command in Workflow Context**

The `run` command follows `download` and precedes ground truth generation. Results stored by `run` are consumed by `wer` for accuracy evaluation and `report` for visualization.

**Sources:** [docs/analysis.md:1-13](), [docs/cli.md:580-614]()

### Stored Data Used By

| Downstream Command | Data Used | Purpose |
|-------------------|-----------|---------|
| `wer` | `transcription` field | Compare against ground truth |
| `report` | All `benchmark_results` | Display statistics and tables |
| `export` | All `benchmark_results` | Package for provider verification |

**Sources:** [docs/cli.md:3-21]()

---

## Troubleshooting

### No Services Available

**Error:**
```
No services available. Please configure API keys.
```

**Solution:** Set required environment variables in `.env` file:
```bash
DEEPGRAM_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here
```

**Sources:** [src/stt_benchmark/cli/benchmark.py:78-83]()

### No Samples Found

**Error:**
```
No samples found. Run 'stt-benchmark download' first.
```

**Solution:** Download audio samples before benchmarking:
```bash
uv run stt-benchmark download --num-samples 100
```

**Sources:** [src/stt_benchmark/cli/benchmark.py:114-116]()

### Test Database WER Calculation

**Issue:** Running `wer --test` shows no WER metrics after test benchmarking.

**Cause:** Ground truth is not automatically copied to test database.

**Solution:** Import ground truth to test database:
```bash
uv run stt-benchmark ground-truth import stt_benchmark_data/ground_truth_runs/<run_id>.jsonl --test
```

**Sources:** [docs/cli.md:550-569]()

---

## Performance Considerations

### Typical Runtime

Runtime depends on:
- **Number of samples**: Linear scaling (100 samples ≈ 1-2 minutes per service)
- **Service latency**: Faster services complete quicker
- **Network conditions**: API call overhead
- **Audio duration**: Longer samples take more time to process

**Estimated runtimes:**
- 100 samples, 1 service: ~1-2 minutes
- 500 samples, 3 services: ~15-30 minutes
- 1000 samples, all services: ~2-4 hours

**Sources:** [docs/analysis.md:77]()

### Concurrent Processing

The `benchmark_batch()` method processes samples sequentially within a service but services are processed sequentially by the CLI. To benchmark multiple services in parallel, run separate commands in different terminals.

**Sources:** [src/stt_benchmark/pipeline/benchmark_runner.py](), [src/stt_benchmark/cli/benchmark.py:136-204]()

---

# Page: ground-truth

# ground-truth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)
- [src/stt_benchmark/cli/ground_truth.py](src/stt_benchmark/cli/ground_truth.py)

</details>



This page documents the main `ground-truth` CLI command, which generates reference transcriptions directly to the database using Google's Gemini API. These transcriptions serve as the baseline for calculating Semantic WER metrics in the benchmarking workflow.

For information about the iterative review workflow with JSONL files and human correction, see [ground-truth iterate & review](#3.3.1). For importing and editing ground truth data, see [ground-truth import & edit](#3.3.2). For understanding what Semantic WER measures and how ground truth is used, see [Semantic WER Evaluation](#5).

---

## Purpose and Scope

The `ground-truth` command transcribes audio samples using Google Gemini and saves the results directly to the database. This provides a fast path for generating reference transcriptions when you don't need human review or iterative refinement.

**What this command does:**
- Transcribes audio samples using Gemini API
- Saves transcriptions directly to `ground_truths` table
- Skips samples that already have ground truth (unless `--force` is used)
- Shows progress with real-time feedback

**When to use this command:**
- Quick benchmarking with AI-generated ground truth
- Initial ground truth generation before WER calculation
- Re-generating ground truth with a different Gemini model

**When to use the iterative workflow instead:**
- High-quality benchmarks requiring human review (see [#3.3.1](#3.3.1))
- Comparing different transcription models or prompts
- Building a validated reference dataset

---

## Command Syntax

```bash
uv run stt-benchmark ground-truth [OPTIONS]
```

### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-n, --limit` | INT | None | Limit number of samples to transcribe |
| `-m, --model` | TEXT | `gemini-3-flash-preview` | Gemini model to use |
| `-f, --force` | BOOL | False | Re-transcribe samples that already have ground truth |

### Examples

```bash
# Generate ground truth for all samples without ground truth
uv run stt-benchmark ground-truth

# Generate for first 50 samples
uv run stt-benchmark ground-truth --limit 50

# Use a specific Gemini model
uv run stt-benchmark ground-truth --model gemini-3-flash-preview

# Force re-transcribe all samples (overwrites existing)
uv run stt-benchmark ground-truth --force

# Force re-transcribe with limit
uv run stt-benchmark ground-truth --force --limit 100
```

**Sources:** [docs/cli.md:142-151](), [src/stt_benchmark/cli/ground_truth.py:18-39]()

---

## System Architecture

### High-Level Command Flow

```mermaid
graph TB
    CLI["CLI Entry Point<br/>generate_ground_truth()"]
    Config["Config System<br/>get_config()"]
    DB["Database Instance<br/>Database()"]
    Gemini["GeminiTranscriber<br/>model: gemini-3-flash-preview"]
    
    subgraph "Sample Selection Logic"
        ForceCheck{"--force<br/>flag?"}
        GetAll["get_all_samples()"]
        GetMissing["get_samples_without_ground_truth()"]
        LimitCheck{"--limit<br/>specified?"}
        ApplyLimit["samples[:limit]"]
    end
    
    subgraph "Transcription Process"
        Batch["transcribe_batch()<br/>with progress_callback"]
        SaveDB["save_incrementally=True<br/>→ insert_ground_truth()"]
    end
    
    subgraph "Database Tables"
        SamplesTable[("samples table<br/>audio metadata")]
        GTTable[("ground_truths table<br/>sample_id, text, model")]
    end
    
    CLI --> Config
    Config --> |"GOOGLE_API_KEY"| CLI
    CLI --> DB
    DB --> ForceCheck
    
    ForceCheck -->|"Yes"| GetAll
    ForceCheck -->|"No"| GetMissing
    
    GetAll --> LimitCheck
    GetMissing --> LimitCheck
    
    LimitCheck -->|"Yes"| ApplyLimit
    LimitCheck -->|"No"| Batch
    ApplyLimit --> Batch
    
    CLI --> Gemini
    Gemini --> Batch
    
    SamplesTable -->|"read"| GetAll
    SamplesTable -->|"read"| GetMissing
    
    Batch --> SaveDB
    SaveDB -->|"write"| GTTable
```

**Sources:** [src/stt_benchmark/cli/ground_truth.py:70-122]()

---

## Technical Implementation

### Main Command Function

The primary entry point is the `generate_ground_truth()` callback function, which executes when the command is run without subcommands.

**Key components:**

1. **Configuration validation** - Checks for `GOOGLE_API_KEY` environment variable
2. **Database initialization** - Creates `Database` instance and calls `initialize()`
3. **Sample selection** - Retrieves samples based on `--force` flag
4. **Transcription** - Uses `GeminiTranscriber.transcribe_batch()`
5. **Progress tracking** - Rich progress bar with callback updates

```python
# Core logic flow (simplified)
async def run():
    db = Database()
    await db.initialize()
    
    # Get samples to process
    if force:
        samples = await db.get_all_samples()
    else:
        samples = await db.get_samples_without_ground_truth()
    
    if limit:
        samples = samples[:limit]
    
    # Transcribe with progress tracking
    transcriber = GeminiTranscriber(model_name=model)
    results = await transcriber.transcribe_batch(
        samples,
        progress_callback=callback,
        save_incrementally=True,
        force=force,
    )
```

**Sources:** [src/stt_benchmark/cli/ground_truth.py:70-122]()

---

### Sample Selection Logic

The command uses different database queries based on the `--force` flag:

**Decision Flow Diagram:**

```mermaid
graph LR
    Start["Start Command"]
    CheckForce{"--force flag<br/>enabled?"}
    GetAll["Database.get_all_samples()<br/>Returns all samples"]
    GetMissing["Database.get_samples_without_ground_truth()<br/>LEFT JOIN ground_truths"]
    CheckEmpty{"samples<br/>empty?"}
    Exit["Exit: All samples<br/>have ground truth"]
    CheckLimit{"--limit<br/>specified?"}
    Slice["Truncate to<br/>samples[:limit]"]
    Process["Process samples"]
    
    Start --> CheckForce
    CheckForce -->|"Yes"| GetAll
    CheckForce -->|"No"| GetMissing
    
    GetAll --> CheckEmpty
    GetMissing --> CheckEmpty
    
    CheckEmpty -->|"Yes"| Exit
    CheckEmpty -->|"No"| CheckLimit
    
    CheckLimit -->|"Yes"| Slice
    CheckLimit -->|"No"| Process
    Slice --> Process
```

**Database queries used:**

- **Without `--force`**: `get_samples_without_ground_truth()` - Uses LEFT JOIN to find samples where `ground_truths.sample_id IS NULL`
- **With `--force`**: `get_all_samples()` - Returns all samples regardless of existing ground truth

**Sources:** [src/stt_benchmark/cli/ground_truth.py:74-87]()

---

### GeminiTranscriber Integration

The command uses `GeminiTranscriber` from the ground truth module to perform transcription:

```mermaid
graph TB
    CLI["ground-truth command"]
    Transcriber["GeminiTranscriber<br/>__init__(model_name)"]
    Batch["transcribe_batch()"]
    Individual["transcribe_sample()"]
    GeminiAPI["Google Gemini API<br/>gemini-3-flash-preview"]
    DB["Database<br/>insert_ground_truth()"]
    
    subgraph "Transcription Loop"
        Progress["Progress Callback<br/>update progress bar"]
        Incremental["save_incrementally=True<br/>Save after each sample"]
    end
    
    CLI -->|"model_name parameter"| Transcriber
    CLI -->|"samples list"| Batch
    
    Batch --> Individual
    Individual -->|"audio + prompt"| GeminiAPI
    GeminiAPI -->|"transcription text"| Individual
    
    Individual --> Progress
    Individual --> Incremental
    
    Incremental -->|"GroundTruth object"| DB
    
    DB -->|"INSERT INTO ground_truths"| DBTable[("ground_truths table")]
```

**Key parameters to `transcribe_batch()`:**

- `samples`: List of `AudioSample` objects
- `progress_callback`: Function called after each sample (updates progress bar)
- `save_incrementally=True`: Saves to database after each transcription
- `force`: Overwrites existing ground truth if True

**Sources:** [src/stt_benchmark/cli/ground_truth.py:89-112]()

---

## Database Schema Interaction

### Ground Truth Table Structure

The command inserts records into the `ground_truths` table with the following schema:

| Column | Type | Description |
|--------|------|-------------|
| `sample_id` | TEXT PRIMARY KEY | References `samples.sample_id` |
| `text` | TEXT | The transcription text |
| `model_used` | TEXT | Gemini model name |
| `generated_at` | TIMESTAMP | When transcription was generated |
| `verified_by` | TEXT | NULL for AI-generated (not human-verified) |
| `verified_at` | TIMESTAMP | NULL for AI-generated |
| `original_text` | TEXT | NULL for direct generation (used by import) |

**Direct generation vs. import:**

When using the main `ground-truth` command, records are saved with:
- `verified_by = NULL` (AI-generated)
- `original_text = NULL` (not a corrected version)

When using `ground-truth import` (see [#3.3.2](#3.3.2)), records may have:
- `verified_by = "human"` (if human-corrected)
- `original_text = <AI transcription>` (preserves original for audit)

**Sources:** [src/stt_benchmark/cli/ground_truth.py:104-109]()

---

## Progress Tracking

The command uses Rich library for real-time progress feedback:

```mermaid
graph LR
    Progress["Rich Progress Bar"]
    Callback["progress_callback(current, total, sample_id)"]
    Update["progress.update(task, completed=current)"]
    
    subgraph "Display Components"
        Text["TextColumn<br/>'Generating ground truth...'"]
        Bar["BarColumn<br/>Visual progress bar"]
        Count["MofNCompleteColumn<br/>'50/100'"]
        Time["TimeElapsedColumn<br/>'0:01:23'"]
    end
    
    Callback --> Update
    Update --> Progress
    
    Progress --> Text
    Progress --> Bar
    Progress --> Count
    Progress --> Time
```

**Callback mechanism:**

The `transcribe_batch()` method calls the progress callback after each sample:

```python
def callback(current, total, sample_id):
    progress.update(task, completed=current)
```

This provides smooth, incremental updates showing:
- Current sample count
- Total samples
- Elapsed time
- Visual progress bar

**Sources:** [src/stt_benchmark/cli/ground_truth.py:92-111]()

---

## Output and Summary

After transcription completes, the command displays:

1. **Success message**: Number of transcriptions generated
2. **Coverage summary**: Total ground truth count vs. total samples

```bash
✓ Generated 100 ground truth transcriptions

Ground truth coverage: 100/1000 samples
```

This coverage information helps users understand:
- How many samples have ground truth
- How many more samples need transcription
- Whether they're ready to run `wer` command

**Sources:** [src/stt_benchmark/cli/ground_truth.py:114-120]()

---

## Error Handling

### Missing API Key

If `GOOGLE_API_KEY` is not set:

```bash
Error: GOOGLE_API_KEY not set

Set the environment variable:
  export GOOGLE_API_KEY='your-api-key'
```

The command exits with code 1 before any database operations.

**Sources:** [src/stt_benchmark/cli/ground_truth.py:58-62]()

---

### Empty Sample Set

If no samples need transcription (all have ground truth and `--force` not used):

```bash
All samples already have ground truth!
```

The command exits gracefully without calling the Gemini API.

**Sources:** [src/stt_benchmark/cli/ground_truth.py:80-82]()

---

## Comparison: Direct Generation vs. Iterative Workflow

| Aspect | `ground-truth` (this command) | `ground-truth iterate` (see [#3.3.1](#3.3.1)) |
|--------|-------------------------------|-----------------------------------------------|
| **Output destination** | Directly to `ground_truths` table | JSONL files in `ground_truth_runs/` |
| **Human review** | No | Yes (via `review` command) |
| **Correction tracking** | None | Saved to `_notes.jsonl` sidecar files |
| **Audit trail** | Minimal (just model name, timestamp) | Complete (original + corrected text) |
| **Speed** | Fast (no extra steps) | Slower (requires import after review) |
| **Best for** | Quick benchmarks, production runs | High-quality datasets, research |
| **Re-running** | Use `--force` to overwrite | Review multiple iterations, compare results |

**Sources:** [docs/cli.md:114-151](), [docs/analysis.md:105-123]()

---

## Typical Usage Patterns

### Basic Workflow

```bash
# 1. Download samples
uv run stt-benchmark download --num-samples 500

# 2. Run STT benchmarks
uv run stt-benchmark run --services deepgram,openai

# 3. Generate ground truth (this command)
uv run stt-benchmark ground-truth

# 4. Calculate WER
uv run stt-benchmark wer

# 5. View results
uv run stt-benchmark report
```

**Sources:** [docs/analysis.md:105-123]()

---

### Incremental Ground Truth Generation

```bash
# Generate ground truth for first batch
uv run stt-benchmark ground-truth --limit 200

# Later, generate for remaining samples
# (automatically skips already-transcribed samples)
uv run stt-benchmark ground-truth
```

**Sources:** [docs/cli.md:142-151]()

---

### Model Comparison

To compare different Gemini models, use `--force` to re-transcribe:

```bash
# First pass with default model
uv run stt-benchmark ground-truth

# Export current results for comparison
uv run stt-benchmark export -s deepgram -o ./results_v1

# Re-transcribe with different model
uv run stt-benchmark ground-truth --model gemini-2.0-flash-exp --force

# Recalculate WER
uv run stt-benchmark wer --force-recalculate

# Compare results
uv run stt-benchmark report
```

**Sources:** [docs/cli.md:142-151]()

---

## Related Commands

- **[run](#3.2)**: Execute STT benchmarks (produces transcriptions to compare)
- **[wer](#3.4)**: Calculate Semantic WER (requires ground truth from this command)
- **[ground-truth iterate](#3.3.1)**: Alternative workflow with human review
- **[ground-truth import](#3.3.2)**: Import JSONL files from iterative workflow
- **[report](#3.5)**: View results (shows ground truth coverage statistics)

---

## Configuration Requirements

### Environment Variables

| Variable | Required | Purpose |
|----------|----------|---------|
| `GOOGLE_API_KEY` | Yes | Access to Gemini API for transcription |

Set in `.env` file or export directly:

```bash
export GOOGLE_API_KEY='your-api-key-here'
```

**Sources:** [src/stt_benchmark/cli/ground_truth.py:58-62]()

---

### Data Directory Structure

The command reads samples from and writes ground truth to the database:

```
stt_benchmark_data/
├── results.db              # Main database (samples + ground_truths tables)
├── audio/                  # Audio files referenced by samples table
│   ├── sample_001.pcm
│   └── ...
└── ground_truth_runs/      # Not used by this command (used by iterate)
```

**Sources:** [docs/cli.md:114-151]()

---

# Page: ground-truth iterate & review

# ground-truth iterate & review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)
- [src/stt_benchmark/cli/ground_truth.py](src/stt_benchmark/cli/ground_truth.py)

</details>



This document covers the `ground-truth iterate` and `ground-truth review` subcommands, which implement an iterative workflow for generating and quality-assuring ground truth transcriptions. This workflow saves AI-generated transcriptions to JSONL files for longitudinal comparison and provides an interactive review interface with audio playback for human correction.

For importing reviewed transcriptions into the database and making direct edits to existing ground truth, see [ground-truth import & edit](#3.3.2). For general ground truth generation that writes directly to the database, see [ground-truth](#3.3).

## Purpose and Workflow Overview

The iterate & review workflow is designed for batch quality assurance of ground truth transcriptions. Unlike the basic `ground-truth` command which writes directly to the database, this workflow:

1. **Generates** transcriptions using Gemini and saves them to timestamped JSONL files
2. **Preserves** AI outputs for comparison across different prompt iterations
3. **Enables** human review with audio playback and in-place correction
4. **Tracks** which samples have been reviewed in sidecar `_notes.jsonl` files
5. **Supports** resumable review sessions spanning multiple work sessions

This approach separates transcription generation from database import, allowing you to iterate on prompts, review outputs, and make corrections before committing to the production database.

## Iterate & Review State Flow

```mermaid
stateDiagram-v2
    [*] --> DownloadedSamples: "Audio samples in database"
    
    DownloadedSamples --> RunIterate: "ground-truth iterate --samples N"
    RunIterate --> TranscribeWithGemini: "Call GeminiTranscriber"
    TranscribeWithGemini --> SaveJSONL: "Save to ground_truth_runs/<timestamp>.jsonl"
    
    SaveJSONL --> ListRuns: "ground-truth list"
    ListRuns --> DisplayRuns: "Show available runs in table"
    
    DisplayRuns --> StartReview: "ground-truth review <run_id>"
    StartReview --> LoadExisting: "Check for _notes.jsonl"
    LoadExisting --> ResumeOrStart: "Resume from last reviewed sample"
    
    ResumeOrStart --> ReviewLoop: "Enter interactive review"
    
    state ReviewLoop {
        [*] --> DisplaySample
        DisplaySample --> WaitForInput: "Show transcription"
        
        WaitForInput --> PlayAudio: "[p] Play audio"
        PlayAudio --> WaitForInput
        
        WaitForInput --> EditText: "[e] Edit transcription"
        EditText --> SaveToNotes: "Write to _notes.jsonl"
        SaveToNotes --> NextSample
        
        WaitForInput --> Approve: "[a] Approve"
        Approve --> SaveToNotes
        
        WaitForInput --> FlagNote: "[n] Flag for review"
        FlagNote --> SaveToNotes
        
        WaitForInput --> Skip: "[Enter] Skip"
        Skip --> NextSample
        
        WaitForInput --> Quit: "[q] Quit"
        
        NextSample --> DisplaySample: "Load next unreviewed sample"
        NextSample --> [*]: "All samples reviewed"
        Quit --> [*]: "Save progress"
    }
    
    ReviewLoop --> ReadyForImport: "Review complete or paused"
    ReadyForImport --> ImportCommand: "ground-truth import <file>"
    ImportCommand --> [*]: "See import & edit page"
    
    note right of SaveJSONL
        File: ground_truth_runs/
        2026-01-20_14-30-00.jsonl
    end note
    
    note right of LoadExisting
        Checks for:
        2026-01-20_14-30-00_notes.jsonl
    end note
```

**Sources:** [src/stt_benchmark/cli/ground_truth.py:126-178](), [docs/cli.md:153-169](), [docs/analysis.md:205-229]()

## The Iterate Command

### Basic Usage

```bash
uv run stt-benchmark ground-truth iterate --samples 100
```

The `iterate` command transcribes a fixed number of samples using Gemini and saves results to a timestamped JSONL file. Each iteration creates a new file, allowing you to compare transcription quality as you refine prompts or test different models.

### Command Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--samples`, `-n` | INT | 100 | Number of samples to transcribe in this iteration |

### Execution Flow

```mermaid
graph TB
    subgraph "CLI Entry Point"
        IterateCmd["iterate_command()<br/>(cli/ground_truth.py:126-178)"]
    end
    
    subgraph "Core Logic"
        RunIteration["run_iteration()<br/>(ground_truth/run_iteration.py)"]
        GetSamples["Database.get_all_samples()"]
        Transcriber["GeminiTranscriber.transcribe_batch()"]
    end
    
    subgraph "Progress Tracking"
        ProgressBar["rich.Progress<br/>with callback"]
    end
    
    subgraph "Output"
        TimestampedFile["ground_truth_runs/<br/>YYYY-MM-DD_HH-MM-SS.jsonl"]
        HeaderRecord["Header record with metadata"]
        SampleRecords["Sample records with transcriptions"]
    end
    
    IterateCmd -->|"calls"| RunIteration
    RunIteration -->|"fetches first N samples"| GetSamples
    RunIteration -->|"transcribes batch"| Transcriber
    Transcriber -->|"updates"| ProgressBar
    Transcriber -->|"returns results"| RunIteration
    
    RunIteration -->|"creates"| TimestampedFile
    RunIteration -->|"writes first"| HeaderRecord
    RunIteration -->|"writes N records"| SampleRecords
    
    style TimestampedFile fill:#f9f9f9
    style IterateCmd fill:#f9f9f9
```

**Sources:** [src/stt_benchmark/cli/ground_truth.py:126-178](), [docs/cli.md:153-169]()

### Output File Structure

Each iteration creates two types of records in the JSONL file:

**Header Record (first line):**
```json
{
  "type": "header",
  "run_id": "2026-01-20_14-30-00",
  "model": "gemini-2.0-flash-exp",
  "num_samples": 100,
  "created_at": "2026-01-20T14:30:00Z"
}
```

**Sample Records (one per sample):**
```json
{
  "type": "sample",
  "sample_id": "f3464b75ac8e9012",
  "transcription": "Resume playing",
  "generated_at": "2026-01-20T14:30:15Z",
  "audio_path": "stt_benchmark_data/audio/f3464b75ac8e9012.pcm",
  "duration": 1.8
}
```

The header record enables the review tool to display metadata and the import command to apply model information to ground truth entries.

**Sources:** [src/stt_benchmark/cli/ground_truth.py:455-463]()

## Listing Available Runs

### Usage

```bash
uv run stt-benchmark ground-truth list
```

The `list` command scans the `stt_benchmark_data/ground_truth_runs/` directory and displays all available iteration runs in a table format.

### Output Format

```
┏━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┓
┃ Run ID              ┃ Model                 ┃ Samples ┃ Reviewed ┃
┡━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━┩
│ 2026-01-20_14-30-00 │ gemini-2.0-flash-exp  │     100 │     45   │
│ 2026-01-19_10-15-00 │ gemini-2.0-flash-exp  │      50 │     50   │
└─────────────────────┴───────────────────────┴─────────┴──────────┘
```

The "Reviewed" column counts entries in the corresponding `_notes.jsonl` file, indicating how many samples have been processed in the review workflow.

**Sources:** [src/stt_benchmark/cli/ground_truth.py:181-217](), [docs/cli.md:223-240]()

## The Review Command

### Basic Usage

```bash
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00
```

The `review` command launches an interactive terminal interface for reviewing transcriptions from a specific iteration run. It requires `ffplay` (from ffmpeg) for audio playback.

### Prerequisites

```bash
# Check if ffplay is available
which ffplay

# Install ffmpeg if needed (includes ffplay)
brew install ffmpeg  # macOS
apt install ffmpeg   # Ubuntu/Debian
```

**Sources:** [src/stt_benchmark/cli/ground_truth.py:219-263](), [docs/cli.md:241-263]()

## Review Interface Controls

### Interactive Commands

| Key | Action | Saves to _notes.jsonl |
|-----|--------|----------------------|
| `p`, `r` | Play / Replay audio | No |
| `e` | Edit transcription (opens text input) | Yes - with corrected text |
| `a` | Approve transcription as correct | Yes - marks as approved |
| `n` | Add note / flag for further review | Yes - with note text |
| `Enter` | Skip to next sample (no action) | No |
| `q` | Quit and save progress | No |

### Review Session Flow

```mermaid
graph TB
    subgraph "Session Start"
        CheckNotes["Load _notes.jsonl<br/>if exists"]
        FindPosition["Find first unreviewed sample"]
    end
    
    subgraph "Sample Display"
        ShowInfo["Display sample info:<br/>• Sample ID<br/>• Duration<br/>• Transcription text<br/>• Progress (X/N)"]
    end
    
    subgraph "User Actions"
        PlayAudio["[p] Play audio<br/>spawn ffplay process"]
        EditText["[e] Edit text<br/>open input prompt"]
        Approve["[a] Approve<br/>mark as correct"]
        Note["[n] Add note<br/>enter note text"]
        Skip["[Enter] Skip<br/>no action"]
        Quit["[q] Quit<br/>save progress"]
    end
    
    subgraph "Data Persistence"
        AppendNotes["Append to _notes.jsonl:<br/>{sample_id, action, ...}"]
        NextSample["Move to next<br/>unreviewed sample"]
    end
    
    CheckNotes --> FindPosition
    FindPosition --> ShowInfo
    
    ShowInfo --> PlayAudio
    ShowInfo --> EditText
    ShowInfo --> Approve
    ShowInfo --> Note
    ShowInfo --> Skip
    ShowInfo --> Quit
    
    PlayAudio --> ShowInfo
    EditText --> AppendNotes
    Approve --> AppendNotes
    Note --> AppendNotes
    
    AppendNotes --> NextSample
    Skip --> NextSample
    
    NextSample --> ShowInfo
    NextSample -->|"All reviewed"| Quit
    
    style AppendNotes fill:#f9f9f9
    style ShowInfo fill:#f9f9f9
```

**Sources:** [docs/cli.md:250-290]()

## Review Progress Persistence

### Resumable Sessions

Review sessions can be paused at any time with `q` and resumed later. The system tracks progress by counting entries in the `_notes.jsonl` file and skips already-reviewed samples.

**Example workflow:**
```bash
# Session 1: Review samples 1-50, then press 'q'
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00
# ... review samples, quit at #50

# Session 2: Automatically resumes from sample #51
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00
# Found 50 existing reviews
# Found 3 existing edits
# Starting from sample 51
```

### Notes File Structure

The `_notes.jsonl` file stores each review action as a separate JSON record:

**Approval record:**
```json
{
  "sample_id": "f3464b75ac8e9012",
  "action": "approve",
  "reviewed_at": "2026-01-20T15:45:32Z"
}
```

**Edit record:**
```json
{
  "sample_id": "a7b2c3d4e5f60123",
  "action": "edit",
  "corrected_text": "Resume playing the podcast",
  "edited_at": "2026-01-20T15:47:18Z"
}
```

**Note record:**
```json
{
  "sample_id": "b8c9d0e1f2g30456",
  "action": "note",
  "note_text": "Background noise makes transcription ambiguous",
  "noted_at": "2026-01-20T15:50:22Z"
}
```

The `import` command reads both the main JSONL file and the `_notes.jsonl` file, applying edits and preserving original AI transcriptions for auditability.

**Sources:** [src/stt_benchmark/cli/ground_truth.py:421-427](), [docs/cli.md:268-290]()

## File System Layout

### Directory Structure

```
stt_benchmark_data/
├── ground_truth_runs/
│   ├── 2026-01-20_14-30-00.jsonl          # AI transcriptions from iterate
│   ├── 2026-01-20_14-30-00_notes.jsonl    # Human edits from review
│   ├── 2026-01-19_10-15-00.jsonl          # Previous iteration
│   └── 2026-01-19_10-15-00_notes.jsonl    # Previous edits
├── audio/
│   └── *.pcm                              # Referenced by sample records
└── results.db                             # Database (written by import)
```

### File Naming Convention

| Pattern | Description | Created By |
|---------|-------------|------------|
| `YYYY-MM-DD_HH-MM-SS.jsonl` | Main iteration file with AI transcriptions | `ground-truth iterate` |
| `YYYY-MM-DD_HH-MM-SS_notes.jsonl` | Sidecar file with human reviews/edits | `ground-truth review` |

The timestamp in the filename serves as the `run_id` used in `list` and `review` commands.

**Sources:** [src/stt_benchmark/cli/ground_truth.py:406-427](), [docs/cli.md:200-221]()

## Code Entity Reference

### CLI Commands

| Function | File | Purpose |
|----------|------|---------|
| `iterate_command()` | [src/stt_benchmark/cli/ground_truth.py:126-178]() | Entry point for `ground-truth iterate` |
| `list_runs_command()` | [src/stt_benchmark/cli/ground_truth.py:181-217]() | Entry point for `ground-truth list` |
| `review_command()` | [src/stt_benchmark/cli/ground_truth.py:219-263]() | Entry point for `ground-truth review` |

### Core Functions

| Function | Module | Purpose |
|----------|--------|---------|
| `run_iteration()` | `stt_benchmark.ground_truth.run_iteration` | Orchestrates transcription and JSONL writing |
| `list_runs()` | `stt_benchmark.ground_truth.run_iteration` | Scans directory for available runs |
| `run_evaluation()` | `stt_benchmark.ground_truth.evaluate_run` | Implements interactive review interface |
| `load_existing_edits()` | `stt_benchmark.ground_truth.run_iteration` | Reads `_notes.jsonl` for resume functionality |
| `get_run_path()` | `stt_benchmark.ground_truth.evaluate_run` | Resolves run_id to file path |

### Classes

| Class | Module | Purpose |
|-------|--------|---------|
| `GeminiTranscriber` | `stt_benchmark.ground_truth.gemini_transcriber` | Handles Gemini API calls for transcription |
| `Database` | `stt_benchmark.storage.database` | Provides database access for samples |

**Sources:** [src/stt_benchmark/cli/ground_truth.py:1-546]()

## Use Cases

### Iterative Prompt Refinement

Generate multiple iterations with different prompts or models to compare quality:

```bash
# Iteration 1: Baseline
uv run stt-benchmark ground-truth iterate --samples 100

# Iteration 2: After prompt refinement
uv run stt-benchmark ground-truth iterate --samples 100

# List and compare
uv run stt-benchmark ground-truth list

# Review both, compare transcriptions manually
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00
uv run stt-benchmark ground-truth review 2026-01-20_15-45-00
```

### Batch Quality Assurance

Review large sample sets in manageable sessions:

```bash
# Week 1: Review 500 samples (100 per session)
uv run stt-benchmark ground-truth iterate --samples 500
uv run stt-benchmark ground-truth review <run_id>  # Session 1: 100 samples, quit
# ... repeat daily

# Week 2: Import after all reviews complete
uv run stt-benchmark ground-truth import stt_benchmark_data/ground_truth_runs/<run_id>.jsonl
```

### Cross-Validation

Have multiple reviewers check different subsets:

```bash
# Reviewer A: Samples 1-50
uv run stt-benchmark ground-truth iterate --samples 50

# Reviewer B: Samples 51-100
uv run stt-benchmark ground-truth iterate --samples 50
```

Each iteration creates independent `_notes.jsonl` files that can be merged during import.

**Sources:** [docs/analysis.md:201-236](), [docs/cli.md:266-290]()

## Integration with Import Command

After completing review sessions, use the `import` command to load ground truth into the database. The import process:

1. Reads the main JSONL file (AI transcriptions)
2. Automatically detects the corresponding `_notes.jsonl` file
3. Merges human corrections with AI transcriptions
4. Stores both corrected text (as ground truth) and original text (for reference)
5. Marks human-edited entries with `verified_by: "human"`

For detailed import documentation, see [ground-truth import & edit](#3.3.2).

**Sources:** [src/stt_benchmark/cli/ground_truth.py:367-546](), [docs/cli.md:183-221]()

---

# Page: ground-truth import & edit

# ground-truth import & edit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)
- [src/stt_benchmark/cli/ground_truth.py](src/stt_benchmark/cli/ground_truth.py)

</details>



This page documents the `ground-truth import` and `ground-truth edit` CLI commands, which load transcriptions from JSONL files into the database and make corrections to existing ground truth entries.

These commands are the final step in the ground truth quality assurance workflow. For information about generating and reviewing ground truth transcriptions, see [ground-truth iterate & review](#3.3.1). For calculating WER metrics using ground truth, see [wer](#3.4).

---

## Overview

The `import` command loads ground truth transcriptions from JSONL files created by `ground-truth iterate` into the SQLite database, automatically merging human corrections from the review process. The `edit` command provides direct database editing for post-import corrections.

**Key responsibilities:**
- Load AI transcriptions from JSONL files into `ground_truths` table
- Automatically detect and merge corrections from `_notes.jsonl` sidecar files
- Preserve both corrected text and original AI transcriptions for auditability
- Support test database isolation via `--test` flag
- Enable direct editing of individual ground truth entries

Sources: [src/stt_benchmark/cli/ground_truth.py:367-545]()

---

## Import Command Architecture

### Command Structure

```bash
uv run stt-benchmark ground-truth import <JSONL_FILE> [OPTIONS]
```

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `JSONL_FILE` | Path | (required) | Path to JSONL file from `ground-truth iterate` |
| `--force, -f` | bool | False | Overwrite existing ground truth entries |
| `--test, -t` | bool | False | Import to `test_results.db` instead of `results.db` |

Sources: [src/stt_benchmark/cli/ground_truth.py:367-384]()

### Import Workflow with Automatic Correction Merging

```mermaid
graph TB
    subgraph "Input Files"
        JSONL["JSONL File<br/>stt_benchmark_data/ground_truth_runs/<br/>2026-01-03_17-00-06.jsonl"]
        NotesFile["Notes File (sidecar)<br/>2026-01-03_17-00-06_notes.jsonl<br/>Created by review command"]
    end
    
    subgraph "import_command() Function"
        ParseArgs["Parse Arguments<br/>jsonl_file, force, test"]
        GetRunID["Extract run_id<br/>run_id = jsonl_path.stem"]
        CheckNotes["Check for notes file<br/>notes_path = parent / f'{run_id}_notes.jsonl'"]
        LoadEdits["load_existing_edits(notes_path)<br/>Returns dict[sample_id, edit_data]"]
    end
    
    subgraph "Database Selection"
        TestFlag{"test flag?"}
        MainDB["Database(db_path=None)<br/>uses results.db"]
        TestDB["Database(db_path=test_results.db)<br/>uses test database"]
    end
    
    subgraph "Import Loop"
        ReadJSONL["Read JSONL line by line<br/>json.loads(line)"]
        HeaderCheck{"type == 'header'?"}
        SampleCheck{"type == 'sample'?"}
        
        ExtractData["Extract:<br/>sample_id<br/>transcription<br/>generated_at"]
        
        ValidateSample{"sample_id in<br/>database?"}
        
        ForceCheck{"force flag OR<br/>no existing GT?"}
        
        CorrectionCheck{"sample_id in<br/>human_edits?"}
        
        CreateGTCorrected["GroundTruth(<br/>text=corrected_text,<br/>original_text=transcription,<br/>verified_by='human',<br/>verified_at=edit_timestamp)"]
        
        CreateGTAI["GroundTruth(<br/>text=transcription,<br/>verified_by=None,<br/>original_text=None)"]
        
        InsertDB["db.insert_ground_truth(gt)"]
    end
    
    subgraph "Database (results.db or test_results.db)"
        GTTable[("ground_truths table<br/>sample_id (PK)<br/>text<br/>original_text<br/>verified_by<br/>verified_at")]
    end
    
    JSONL --> ParseArgs
    ParseArgs --> GetRunID
    GetRunID --> CheckNotes
    CheckNotes --> LoadEdits
    NotesFile -.->|"if exists"| LoadEdits
    
    LoadEdits --> TestFlag
    TestFlag -->|"False"| MainDB
    TestFlag -->|"True"| TestDB
    
    MainDB --> ReadJSONL
    TestDB --> ReadJSONL
    
    ReadJSONL --> HeaderCheck
    HeaderCheck -->|"Yes"| SampleCheck
    HeaderCheck -->|"No"| SampleCheck
    SampleCheck -->|"Yes"| ExtractData
    SampleCheck -->|"No"| ReadJSONL
    
    ExtractData --> ValidateSample
    ValidateSample -->|"No: skip"| ReadJSONL
    ValidateSample -->|"Yes"| ForceCheck
    
    ForceCheck -->|"No: skip"| ReadJSONL
    ForceCheck -->|"Yes"| CorrectionCheck
    
    CorrectionCheck -->|"Yes"| CreateGTCorrected
    CorrectionCheck -->|"No"| CreateGTAI
    
    CreateGTCorrected --> InsertDB
    CreateGTAI --> InsertDB
    
    InsertDB --> GTTable
    GTTable -.->|"next record"| ReadJSONL
    
    style NotesFile fill:#f9f9f9
    style CreateGTCorrected fill:#e8f5e9
    style CreateGTAI fill:#fff9e6
```

**Workflow Explanation:**

1. **File Detection**: Extract run ID from JSONL filename, automatically check for `_notes.jsonl` sidecar file
2. **Correction Loading**: Parse notes file using `load_existing_edits()` into `dict[sample_id, edit_data]`
3. **Database Selection**: Route to main or test database based on `--test` flag
4. **Record Processing**: Parse each JSONL line, handle header and sample records
5. **Sample Validation**: Skip samples not in local database (must be downloaded first)
6. **Conflict Handling**: Respect existing ground truth unless `--force` flag set
7. **Correction Merging**: For each sample, check if correction exists in notes dictionary
8. **GroundTruth Creation**: Create model with corrected text + original text, or AI text alone
9. **Database Insertion**: Insert via `db.insert_ground_truth()` to persist

Sources: [src/stt_benchmark/cli/ground_truth.py:399-545]()

### JSONL File Structure and Notes File Relationship

```mermaid
graph TB
    subgraph "Main JSONL File (2026-01-03_17-00-06.jsonl)"
        Header["Header Record:<br/>{<br/>  'type': 'header',<br/>  'run_id': '2026-01-03_17-00-06',<br/>  'model': 'gemini-2.0-flash-exp',<br/>  'num_samples': 100<br/>}"]
        
        Sample1["Sample Record:<br/>{<br/>  'type': 'sample',<br/>  'sample_id': 'abc123',<br/>  'transcription': 'Resume playing',<br/>  'generated_at': '2026-01-03T17:05:23Z'<br/>}"]
        
        Sample2["Sample Record:<br/>{<br/>  'type': 'sample',<br/>  'sample_id': 'def456',<br/>  'transcription': 'Stop the music',<br/>  'generated_at': '2026-01-03T17:05:24Z'<br/>}"]
    end
    
    subgraph "Notes File (2026-01-03_17-00-06_notes.jsonl)"
        Edit1["Edit Record:<br/>{<br/>  'type': 'edit',<br/>  'sample_id': 'abc123',<br/>  'original_text': 'Resume playing',<br/>  'corrected_text': 'Resuming playback',<br/>  'edited_at': '2026-01-03T18:30:00Z',<br/>  'action': 'edited'<br/>}"]
        
        Note1["Note Record:<br/>{<br/>  'type': 'note',<br/>  'sample_id': 'def456',<br/>  'note': 'Background noise',<br/>  'action': 'noted'<br/>}"]
    end
    
    subgraph "Import Result in Database"
        GT1["ground_truths row:<br/>sample_id='abc123'<br/>text='Resuming playback'<br/>original_text='Resume playing'<br/>verified_by='human'<br/>verified_at='2026-01-03T18:30:00Z'"]
        
        GT2["ground_truths row:<br/>sample_id='def456'<br/>text='Stop the music'<br/>original_text=NULL<br/>verified_by=NULL<br/>verified_at=NULL"]
    end
    
    Header -.->|"metadata only"| Import
    Sample1 --> Import[("import command")]
    Sample2 --> Import
    
    Edit1 -->|"override text"| Import
    Note1 -.->|"not imported"| Import
    
    Import -->|"abc123: corrected"| GT1
    Import -->|"def456: AI only"| GT2
    
    style Edit1 fill:#e8f5e9
    style GT1 fill:#e8f5e9
```

**Key Points:**

- **Main JSONL**: Contains all AI transcriptions from `ground-truth iterate`
- **Notes JSONL**: Contains human corrections from `ground-truth review` (only edited samples)
- **Automatic Merging**: Import detects notes file by appending `_notes.jsonl` to run ID
- **Record Types**: Only `type: 'edit'` records are applied; `type: 'note'` records are informational
- **Auditability**: Both corrected and original text are stored in database

Sources: [src/stt_benchmark/cli/ground_truth.py:418-427](), [src/stt_benchmark/cli/ground_truth.py:493-525]()

### Database Operations

```mermaid
graph TB
    subgraph "Database Class (storage/database.py)"
        Init["Database(db_path=Optional[Path])<br/>db_path=None → results.db<br/>db_path=test_results.db → test DB"]
        
        GetSamples["await get_all_samples()<br/>Returns List[Sample]<br/>Used to validate sample_ids"]
        
        GetGT["await get_ground_truth(sample_id)<br/>Returns Optional[GroundTruth]<br/>Check existing before insert"]
        
        InsertGT["await insert_ground_truth(gt: GroundTruth)<br/>INSERT OR REPLACE INTO ground_truths"]
        
        GetCount["await get_ground_truth_count()<br/>Returns int<br/>Show coverage after import"]
    end
    
    subgraph "GroundTruth Model (models.py)"
        GTModel["@dataclass GroundTruth:<br/>sample_id: str<br/>text: str<br/>model_used: str<br/>generated_at: datetime<br/>verified_by: Optional[str]<br/>verified_at: Optional[datetime]<br/>original_text: Optional[str]"]
    end
    
    subgraph "Import Loop Logic"
        ValidateLoop["For each JSONL record:<br/>1. Check sample_id in get_all_samples()<br/>2. Check existing with get_ground_truth()<br/>3. Create GroundTruth model<br/>4. Call insert_ground_truth()"]
    end
    
    Init --> GetSamples
    GetSamples --> ValidateLoop
    ValidateLoop --> GetGT
    ValidateLoop --> GTModel
    GTModel --> InsertGT
    InsertGT --> GetCount
```

Sources: [src/stt_benchmark/cli/ground_truth.py:434-543]()

---

## Import Command Examples

### Basic Import

```bash
# Import AI transcriptions from iterate run
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl
```

**Output:**
```
STT Benchmark - Import Ground Truth

File: stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl
Model: gemini-2.0-flash-exp
Total samples in file: 100
Samples in database: 1000

✓ Imported 100 ground truth transcriptions

Ground truth coverage: 100/1000 samples
```

Sources: [docs/cli.md:186-194]()

### Import with Human Corrections

```bash
# Import with automatic correction merging
# Assumes 2026-01-03_17-00-06_notes.jsonl exists in same directory
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl
```

**Output:**
```
STT Benchmark - Import Ground Truth

File: stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl
Found 12 human corrections in notes file
Model: gemini-2.0-flash-exp
Total samples in file: 100
Samples in database: 1000

✓ Imported 100 ground truth transcriptions
  (12 with human corrections)

Ground truth coverage: 100/1000 samples
```

Sources: [docs/cli.md:196-214](), [src/stt_benchmark/cli/ground_truth.py:423-427]()

### Force Overwrite Existing Entries

```bash
# Re-import after additional review edits
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl \
  --force
```

**Output:**
```
✓ Imported 100 ground truth transcriptions
  (15 with human corrections)
```

The `--force` flag overwrites existing entries, allowing you to apply additional corrections after re-reviewing a run.

Sources: [docs/cli.md:620-621](), [src/stt_benchmark/cli/ground_truth.py:480-484]()

### Import to Test Database

```bash
# Import ground truth for test runs
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl \
  --test
```

**Important:** Test database is completely separate from production. Ground truth must be imported to test database before running `wer --test`.

Sources: [docs/cli.md:552-569](), [src/stt_benchmark/cli/ground_truth.py:413-432]()

---

## Edit Command Architecture

### Command Structure

```bash
uv run stt-benchmark ground-truth edit <SAMPLE_ID> [OPTIONS]
```

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `SAMPLE_ID` | str | (required) | Sample ID to edit (can be partial prefix) |
| `--text, -t` | str | None | New transcription (interactive if omitted) |

Sources: [src/stt_benchmark/cli/ground_truth.py:265-277]()

### Edit Workflow

```mermaid
graph TB
    subgraph "edit_command() Function"
        ParseArgs["Parse Arguments<br/>sample_id (partial OK)<br/>text (optional)"]
    end
    
    subgraph "Sample Lookup"
        GetAll["db.get_all_samples()<br/>Returns List[Sample]"]
        Match["Filter samples:<br/>[s for s in samples<br/> if s.sample_id.startswith(sample_id)]"]
        
        CountCheck{"len(matching)"}
        NoMatch["Console: 'No sample found'<br/>Exit(1)"]
        MultiMatch["Console: List matches<br/>'Provide more specific ID'<br/>Exit(1)"]
        OneMatch["sample = matching[0]"]
    end
    
    subgraph "Ground Truth Retrieval"
        GetGT["gt = await db.get_ground_truth(sample.sample_id)"]
        GTCheck{"gt exists?"}
        NoGT["Console: 'No ground truth found'<br/>'Run ground-truth or import first'<br/>Exit(1)"]
        ShowCurrent["Console:<br/>Current text: gt.text<br/>Original AI text: gt.original_text<br/>Verified by: gt.verified_by"]
    end
    
    subgraph "Text Input"
        TextProvided{"--text<br/>provided?"}
        UseProvided["new_text = text"]
        Interactive["Console: 'Enter new transcription'<br/>new_text = input().strip()"]
        EmptyCheck{"new_text<br/>is empty?"}
        Cancel["Console: 'Cancelled'<br/>Return"]
        UnchangedCheck{"new_text == gt.text?"}
        Unchanged["Console: 'Text unchanged'<br/>Return"]
    end
    
    subgraph "Database Update"
        UpdateGT["await db.update_ground_truth_text(<br/>  sample_id,<br/>  new_text,<br/>  verified_by='human'<br/>)"]
        
        Success{"success?"}
        ShowSuccess["Console:<br/>'✓ Updated ground truth'<br/>Old: {gt.text}<br/>New: {new_text}"]
        ShowError["Console: 'Failed to update'"]
    end
    
    subgraph "Database (results.db)"
        UpdateSQL["UPDATE ground_truths<br/>SET text = new_text,<br/>    verified_by = 'human',<br/>    verified_at = NOW()<br/>WHERE sample_id = sample_id"]
    end
    
    ParseArgs --> GetAll
    GetAll --> Match
    Match --> CountCheck
    
    CountCheck -->|"0"| NoMatch
    CountCheck -->|"> 1"| MultiMatch
    CountCheck -->|"1"| OneMatch
    
    OneMatch --> GetGT
    GetGT --> GTCheck
    GTCheck -->|"False"| NoGT
    GTCheck -->|"True"| ShowCurrent
    
    ShowCurrent --> TextProvided
    TextProvided -->|"True"| UseProvided
    TextProvided -->|"False"| Interactive
    
    UseProvided --> EmptyCheck
    Interactive --> EmptyCheck
    EmptyCheck -->|"True"| Cancel
    EmptyCheck -->|"False"| UnchangedCheck
    
    UnchangedCheck -->|"True"| Unchanged
    UnchangedCheck -->|"False"| UpdateGT
    
    UpdateGT --> UpdateSQL
    UpdateSQL --> Success
    Success -->|"True"| ShowSuccess
    Success -->|"False"| ShowError
    
    style UpdateGT fill:#e8f5e9
    style ShowSuccess fill:#e8f5e9
```

**Workflow Explanation:**

1. **Prefix Matching**: Sample ID can be partial; command finds samples where `sample_id.startswith(input)`
2. **Ambiguity Handling**: If multiple matches, list them and require more specific ID
3. **Validation**: Ensure ground truth exists before editing
4. **Input Modes**: Direct via `--text` flag, or interactive prompt
5. **Change Detection**: Skip update if new text matches current text
6. **Metadata Update**: Automatically sets `verified_by='human'` and `verified_at=NOW()`

Sources: [src/stt_benchmark/cli/ground_truth.py:288-364]()

---

## Edit Command Examples

### Interactive Mode

```bash
# Edit with interactive prompt
uv run stt-benchmark ground-truth edit f3464b75
```

**Interactive Session:**
```
STT Benchmark - Edit Ground Truth

Sample: f3464b75a9e2c1d8
Duration: 5.2s

Current text: "Resume playing"
Original AI text: "Resume playing"

Enter new transcription (or press Enter to cancel):
> Resuming playback

✓ Updated ground truth
  Old: "Resume playing"
  New: "Resuming playback"
```

Sources: [docs/cli.md:305-309](), [src/stt_benchmark/cli/ground_truth.py:333-361]()

### Direct Mode

```bash
# Edit with --text flag (non-interactive)
uv run stt-benchmark ground-truth edit f3464b75 --text "Resuming playback"
```

**Output:**
```
STT Benchmark - Edit Ground Truth

Sample: f3464b75a9e2c1d8
Duration: 5.2s

Current text: "Resume playing"

✓ Updated ground truth
  Old: "Resume playing"
  New: "Resuming playback"
```

Sources: [docs/cli.md:308-309]()

### Partial Sample ID

```bash
# Works with partial ID (prefix matching)
uv run stt-benchmark ground-truth edit f346 --text "Resuming playback"
```

If multiple samples match prefix:
```
Multiple samples match 'f346':
  f3464b75a9e2c1d8
  f346a2c1d8e5b9f7
  f346c8d2a1e9b5f3
  ... and 7 more

Please provide a more specific ID.
```

Sources: [docs/cli.md:311-312](), [src/stt_benchmark/cli/ground_truth.py:302-310]()

---

## GroundTruth Data Model

### Database Schema

```mermaid
erDiagram
    ground_truths {
        TEXT sample_id PK "Foreign key to samples"
        TEXT text "Current ground truth (corrected or AI)"
        TEXT model_used "Gemini model name"
        DATETIME generated_at "When AI transcribed"
        TEXT verified_by "NULL or 'human'"
        DATETIME verified_at "When human verified"
        TEXT original_text "Original AI transcription (if corrected)"
    }
    
    samples {
        TEXT sample_id PK "Unique identifier"
        INTEGER dataset_index "Index in HF dataset"
        REAL duration_seconds "Audio duration"
        TEXT audio_path "Path to PCM file"
    }
    
    ground_truths ||--|| samples : "references"
```

**Field Descriptions:**

| Field | Purpose |
|-------|---------|
| `sample_id` | Primary key, foreign key to `samples` table |
| `text` | **Current ground truth** - used for WER calculations (corrected if available, else AI) |
| `original_text` | **Original AI transcription** - preserved when human correction applied (NULL if no correction) |
| `verified_by` | `NULL` for AI-only, `'human'` if corrected via review or edit |
| `verified_at` | Timestamp of human verification |
| `model_used` | Gemini model that generated original transcription |
| `generated_at` | When AI transcription was created |

**Auditability Design:**
- Both corrected and original text are stored
- Verification metadata tracks who/when text was validated
- Allows reconstruction of correction history

Sources: [src/stt_benchmark/cli/ground_truth.py:503-524]()

### Verification States

```mermaid
stateDiagram-v2
    [*] --> NoGroundTruth: Sample downloaded
    
    NoGroundTruth --> AIOnly: ground-truth iterate (JSONL)
    
    state "AI Transcription Only" as AIOnly {
        AIOnly: text = AI transcription
        AIOnly: original_text = NULL
        AIOnly: verified_by = NULL
    }
    
    AIOnly --> HumanCorrected: import with _notes.jsonl
    AIOnly --> HumanCorrected: ground-truth edit
    
    state "Human Corrected" as HumanCorrected {
        HumanCorrected: text = corrected text
        HumanCorrected: original_text = AI transcription
        HumanCorrected: verified_by = "human"
        HumanCorrected: verified_at = timestamp
    }
    
    HumanCorrected --> HumanCorrected: edit again (updates text)
    HumanCorrected --> HumanCorrected: import --force (re-apply corrections)
    
    AIOnly --> [*]: Used for WER (wer command)
    HumanCorrected --> [*]: Used for WER (wer command)
```

Sources: [src/stt_benchmark/cli/ground_truth.py:493-525](), [src/stt_benchmark/cli/ground_truth.py:348-353]()

---

## Common Workflows

### Workflow 1: Import After Review

```bash
# 1. Generate transcriptions to JSONL
uv run stt-benchmark ground-truth iterate --samples 100

# 2. Review and correct (creates _notes.jsonl)
uv run stt-benchmark ground-truth review 2026-01-03_17-00-06

# 3. Import with automatic correction merging
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl

# 4. Calculate WER with corrected ground truth
uv run stt-benchmark wer --force-recalculate
```

Sources: [docs/cli.md:584-604]()

### Workflow 2: Post-Import Corrections

```bash
# Option 1: Direct database edit
uv run stt-benchmark ground-truth edit abc123 --text "Correct transcription"

# Option 2: Re-review and re-import
uv run stt-benchmark ground-truth review 2026-01-03_17-00-06
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl \
  --force

# After either option: recalculate WER
uv run stt-benchmark wer --force-recalculate
```

Sources: [docs/cli.md:631-641]()

### Workflow 3: Test Database

```bash
# 1. Run test benchmarks
uv run stt-benchmark run --test --limit 100

# 2. Import ground truth to test database
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl \
  --test

# 3. Calculate WER on test data
uv run stt-benchmark wer --test

# 4. View results
uv run stt-benchmark report --test
```

**Important:** Ground truth must be imported separately to test database. It does not automatically copy from production database.

Sources: [docs/cli.md:550-569]()

---

## File Organization

### Ground Truth Runs Directory Structure

```
stt_benchmark_data/
├── ground_truth_runs/
│   ├── 2026-01-03_17-00-06.jsonl          ← Main JSONL (import THIS)
│   ├── 2026-01-03_17-00-06_notes.jsonl    ← Sidecar (auto-detected)
│   ├── 2026-01-04_10-30-00.jsonl
│   ├── 2026-01-04_10-30-00_notes.jsonl
│   └── ...
├── results.db                              ← Production database
└── test_results.db                         ← Test database
```

**Naming Convention:**
- Main JSONL: `<timestamp>.jsonl` (created by `ground-truth iterate`)
- Notes file: `<timestamp>_notes.jsonl` (created by `ground-truth review`)
- Import detects notes automatically: `f"{run_id}_notes.jsonl"`

Sources: [src/stt_benchmark/cli/ground_truth.py:419-421]()

---

## Import Output and Statistics

### Console Output Breakdown

```
STT Benchmark - Import Ground Truth

File: stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl
Found 12 human corrections in notes file          ← Notes file detected
Model: gemini-2.0-flash-exp                       ← From header record
Total samples in file: 100                        ← From header record
Samples in database: 1000                         ← get_all_samples() count

✓ Imported 100 ground truth transcriptions        ← Successful imports
  (12 with human corrections)                     ← Corrections applied
Skipped 5 (already exist, use --force to overwrite) ← Existing entries
Skipped 2 (sample not in database)                ← Samples not downloaded

Ground truth coverage: 100/1000 samples           ← get_ground_truth_count()
```

Sources: [src/stt_benchmark/cli/ground_truth.py:529-542]()

---

## Error Handling

### Common Import Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `File not found` | Invalid JSONL path | Check path, use full path from `ground_truth_runs/` |
| `No samples in database` | Database empty | Run `download` command first |
| `Skipped N (sample not in database)` | JSONL contains samples not downloaded | Normal if you downloaded different samples than in JSONL |
| `Skipped N (already exist)` | Ground truth already imported | Use `--force` to overwrite |

Sources: [src/stt_benchmark/cli/ground_truth.py:407-410](), [src/stt_benchmark/cli/ground_truth.py:442-444]()

### Common Edit Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `No sample found matching: <id>` | Sample ID doesn't exist | Check sample ID with `sqlite3 results.db "SELECT sample_id FROM samples LIMIT 10"` |
| `Multiple samples match` | Partial ID too ambiguous | Provide more characters of sample ID |
| `No ground truth found` | Sample not transcribed yet | Run `ground-truth` or `import` first |

Sources: [src/stt_benchmark/cli/ground_truth.py:298-310](), [src/stt_benchmark/cli/ground_truth.py:319-323]()

---

## Implementation Details

### Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `import_command()` | [src/stt_benchmark/cli/ground_truth.py:367-545]() | Main import command implementation |
| `edit_command()` | [src/stt_benchmark/cli/ground_truth.py:265-364]() | Direct database editing |
| `load_existing_edits()` | [src/stt_benchmark/ground_truth/run_iteration.py]() | Parse `_notes.jsonl` into dict |
| `Database.insert_ground_truth()` | [src/stt_benchmark/storage/database.py]() | INSERT OR REPLACE SQL operation |
| `Database.update_ground_truth_text()` | [src/stt_benchmark/storage/database.py]() | UPDATE with verification metadata |
| `Database.get_ground_truth()` | [src/stt_benchmark/storage/database.py]() | Fetch existing ground truth |

Sources: [src/stt_benchmark/cli/ground_truth.py:1-546]()

---

## Related Commands

- **[ground-truth iterate & review](#3.3.1)** - Generate JSONL files and create corrections
- **[wer](#3.4)** - Calculate Semantic WER using imported ground truth
- **[Database Schema](#8.1)** - Complete database schema reference
- **[Test vs Production Databases](#6.3)** - Understanding database isolation

---

# Page: wer

# wer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



This page documents the `wer` CLI command, which calculates Semantic WER (Word Error Rate) metrics by comparing STT service transcriptions against ground truth using Claude for LLM-based semantic evaluation. The command processes benchmark results, normalizes text, invokes Claude for error classification, and stores WER metrics in the database.

For conceptual understanding of what Semantic WER measures and why it differs from traditional WER, see [What Semantic WER Measures](#5.1). For details on Claude's evaluation methodology and reasoning traces, see [Claude-Based Evaluation](#5.2).

---

## Command Synopsis

```bash
uv run stt-benchmark wer [OPTIONS]
```

The `wer` command calculates semantic accuracy metrics for STT service transcriptions by comparing them against ground truth references. Unlike traditional WER which penalizes all text differences equally, this command uses Claude 3.5 Sonnet to perform semantic comparison that ignores superficial differences (punctuation, contractions, filler words) while focusing on errors that would impact downstream LLM applications.

**Prerequisites:**
- Benchmark results must exist from `run` command ([run](#3.2))
- Ground truth transcriptions must exist from `ground-truth` command ([ground-truth](#3.3))
- `ANTHROPIC_API_KEY` must be configured in `.env`

**Primary outputs:**
- `wer_metrics` table entries with per-sample accuracy metrics
- `semantic_wer_traces` table entries with Claude's full reasoning traces

Sources: [docs/cli.md:319-366](), [README.md:176-184]()

---

## Command Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-s, --services` | TEXT | all | Services to evaluate (comma-separated or 'all') |
| `-m, --model` | TEXT | - | Filter by model name (when service has multiple models) |
| `-f, --force-recalculate` | BOOL | False | Delete existing WER metrics and recalculate from scratch |
| `-t, --test` | BOOL | False | Use test database (`test_results.db`) instead of main database |

### Option Details

**`--services`**: By default, calculates WER for all services that have benchmark results and corresponding ground truth. Specify service names to limit calculation:

```bash
# Calculate for specific services only
uv run stt-benchmark wer --services deepgram,openai

# Calculate for all services with data
uv run stt-benchmark wer --services all
```

**`--force-recalculate`**: Deletes existing `wer_metrics` entries before recalculating. Use this when:
- Ground truth has been updated via `ground-truth edit` or re-import
- You want to regenerate Claude reasoning traces
- Testing changes to normalization or WER calculation logic

```bash
# Force fresh calculation for all services
uv run stt-benchmark wer --force-recalculate

# Force recalculate for specific service
uv run stt-benchmark wer --services deepgram --force-recalculate
```

**`--test`**: Operates on test database instead of production database. Important: test database requires separate ground truth import via `ground-truth import --test`.

```bash
# Calculate WER on test data
uv run stt-benchmark wer --test
```

Sources: [docs/cli.md:327-350](), [docs/cli.md:617-641]()

---

## WER Calculation Workflow

```mermaid
graph TB
    Start["wer command invoked"]
    
    LoadConfig["Load database configuration<br/>(--test flag determines DB path)"]
    
    QueryData["Query benchmark_results JOIN ground_truths<br/>Filter by --services, --model"]
    
    CheckExisting{"Existing WER metrics?"}
    
    ForceCheck{"--force-recalculate?"}
    
    DeleteMetrics["DELETE FROM wer_metrics<br/>WHERE service matches"]
    
    SkipSample["Skip sample<br/>(metrics already exist)"]
    
    Normalize["Text normalization<br/>normalize_for_wer()"]
    
    ClaudeAPI["Claude API call<br/>anthropic.messages.create()"]
    
    ParseResponse["Parse Claude response<br/>Extract: substitutions, deletions, insertions"]
    
    CalcWER["Calculate WER<br/>total_errors / reference_words"]
    
    InsertMetrics["INSERT INTO wer_metrics<br/>(sample_id, service, wer, errors...)"]
    
    InsertTrace["INSERT INTO semantic_wer_traces<br/>(full Claude reasoning)"]
    
    NextSample{"More samples?"}
    
    Summary["Display summary statistics<br/>(total samples, mean WER, errors)"]
    
    Start --> LoadConfig
    LoadConfig --> QueryData
    QueryData --> CheckExisting
    
    CheckExisting -->|Yes| ForceCheck
    CheckExisting -->|No| Normalize
    
    ForceCheck -->|Yes| DeleteMetrics
    ForceCheck -->|No| SkipSample
    
    DeleteMetrics --> Normalize
    SkipSample --> NextSample
    
    Normalize --> ClaudeAPI
    ClaudeAPI --> ParseResponse
    ParseResponse --> CalcWER
    CalcWER --> InsertMetrics
    InsertMetrics --> InsertTrace
    InsertTrace --> NextSample
    
    NextSample -->|Yes| CheckExisting
    NextSample -->|No| Summary
```

**WER Calculation Workflow**

The command processes each (service, sample_id) pair that has both a benchmark transcription and ground truth. For each pair, it normalizes both texts, sends them to Claude for semantic comparison, parses the error counts, calculates the WER percentage, and stores results with full reasoning traces.

Sources: [docs/cli.md:319-366](), [docs/analysis.md:125-153]()

---

## Implementation Architecture

```mermaid
graph TB
    subgraph "CLI Layer"
        WERCommand["cli/wer.py<br/>wer() function"]
        Args["Click arguments:<br/>services, model,<br/>force_recalculate, test"]
    end
    
    subgraph "Database Layer"
        DBManager["storage/database.py<br/>DatabaseManager"]
        BenchmarkResults["benchmark_results table"]
        GroundTruths["ground_truths table"]
        WERMetrics["wer_metrics table"]
        SemanticTraces["semantic_wer_traces table"]
    end
    
    subgraph "WER Calculation Engine"
        Calculator["analysis/semantic_wer.py<br/>SemanticWERCalculator"]
        Normalizer["normalize_for_wer()<br/>Text preprocessing"]
        ClaudeClient["Anthropic SDK<br/>anthropic.messages.create()"]
        Parser["parse_claude_response()<br/>Extract error counts"]
    end
    
    subgraph "External Service"
        ClaudeAPI["Claude 3.5 Sonnet API<br/>claude-3-5-sonnet-20241022"]
    end
    
    WERCommand --> Args
    Args --> DBManager
    
    DBManager --> BenchmarkResults
    DBManager --> GroundTruths
    
    BenchmarkResults -->|"SELECT transcription"| Calculator
    GroundTruths -->|"SELECT ground_truth"| Calculator
    
    Calculator --> Normalizer
    Normalizer -->|"normalized texts"| ClaudeClient
    
    ClaudeClient -->|"HTTP request"| ClaudeAPI
    ClaudeAPI -->|"JSON response"| Parser
    
    Parser -->|"error counts"| Calculator
    Calculator -->|"wer, errors"| WERMetrics
    Calculator -->|"reasoning trace"| SemanticTraces
    
    WERMetrics --> DBManager
    SemanticTraces --> DBManager
```

**WER Command Architecture and Code Flow**

The `wer` command orchestrates semantic WER calculation by querying paired benchmark/ground truth data, normalizing text, invoking Claude for semantic comparison, and persisting metrics with reasoning traces.

Sources: [docs/cli.md:319-366](), [README.md:222-240]()

---

## Database Interactions

### Input Queries

The command reads from two tables to build comparison pairs:

**Query benchmark transcriptions:**
```sql
SELECT sample_id, service_name, model, transcription
FROM benchmark_results
WHERE error IS NULL
  AND service_name IN (...)  -- filtered by --services
  AND model = ...             -- filtered by --model if specified
```

**Query ground truth:**
```sql
SELECT sample_id, ground_truth, normalized_ground_truth
FROM ground_truths
WHERE sample_id IN (...)  -- samples from benchmark_results
```

Only samples with both benchmark result AND ground truth are processed. Missing ground truth causes samples to be skipped with a warning.

### Output Schema

**`wer_metrics` table structure:**

| Column | Type | Description |
|--------|------|-------------|
| `sample_id` | TEXT | Foreign key to samples table |
| `service_name` | TEXT | STT service identifier |
| `model` | TEXT | Model name (if applicable) |
| `wer` | REAL | Word Error Rate as decimal (0.0 to 1.0+) |
| `substitutions` | INTEGER | Number of substitution errors |
| `deletions` | INTEGER | Number of deletion errors |
| `insertions` | INTEGER | Number of insertion errors |
| `reference_words` | INTEGER | Total words in normalized ground truth |
| `normalized_reference` | TEXT | Normalized ground truth text (auditable) |
| `normalized_hypothesis` | TEXT | Normalized STT transcription (auditable) |
| `created_at` | TIMESTAMP | Calculation timestamp |

**WER calculation formula:**
```
WER = (substitutions + deletions + insertions) / reference_words
```

**`semantic_wer_traces` table structure:**

| Column | Type | Description |
|--------|------|-------------|
| `sample_id` | TEXT | Foreign key to samples table |
| `service_name` | TEXT | STT service identifier |
| `model` | TEXT | Model name (if applicable) |
| `claude_reasoning` | TEXT | Full Claude response with error analysis |
| `created_at` | TIMESTAMP | Trace timestamp |

The traces table stores Claude's complete reasoning for transparency and debugging. Providers can review these traces to understand why specific errors were counted.

Sources: [README.md:214-220](), [docs/cli.md:472-489]()

---

## Text Normalization

Before sending texts to Claude, both ground truth and hypothesis undergo normalization via `normalize_for_wer()`:

**Normalization operations:**
- Convert to lowercase
- Remove punctuation
- Expand common contractions (don't → do not)
- Remove filler words (um, uh, like)
- Normalize whitespace (multiple spaces → single space)
- Trim leading/trailing whitespace

**Normalized texts are stored** in `wer_metrics.normalized_reference` and `wer_metrics.normalized_hypothesis` for auditability. This allows providers to verify WER calculations by seeing exactly what texts were compared.

**Example normalization:**
```
Original:    "Um, I don't think that's correct!"
Normalized:  "i do not think that is correct"
```

The normalization ensures Claude focuses on semantic content rather than superficial formatting differences.

Sources: [README.md:129-142](), [docs/cli.md:352-366]()

---

## Claude Integration

### API Call Details

**Model:** `claude-3-5-sonnet-20241022`

**Prompt structure:**
```
You are evaluating speech-to-text transcription quality.

Reference (ground truth): {normalized_reference}
Hypothesis (STT output): {normalized_hypothesis}

Count semantic errors only:
- Substitutions: wrong words that change meaning
- Deletions: missing words that change intent
- Insertions: extra words (hallucinations)

Ignore:
- Punctuation, capitalization (already normalized)
- Contractions vs expanded forms
- Singular/plural variations
- Filler words
- Number format differences (3 vs three)

Return JSON:
{
  "substitutions": <int>,
  "deletions": <int>,
  "insertions": <int>,
  "reasoning": "<explanation>"
}
```

**Response parsing:**
Claude's JSON response is parsed to extract error counts. The full response (including reasoning) is stored in `semantic_wer_traces` for transparency.

**Error handling:**
- API failures: retry logic (implementation-specific)
- Invalid JSON: logged as error, sample skipped
- Missing ground truth: sample skipped with warning

Sources: [README.md:129-142](), [docs/cli.md:352-366]()

---

## Common Use Cases

### Initial WER Calculation

After running benchmarks and generating ground truth:

```bash
# Calculate WER for all services
uv run stt-benchmark wer

# Calculate for specific services only
uv run stt-benchmark wer --services deepgram,openai
```

**Expected output:**
```
Calculating semantic WER for deepgram...
Processing 998/1000 samples (2 missing ground truth)
✓ Calculated WER for 998 samples
  Mean WER: 1.64%
  Samples with errors: 217 (21.7%)
```

### Recalculating After Ground Truth Updates

When ground truth is corrected via `ground-truth edit` or re-import:

```bash
# Update ground truth
uv run stt-benchmark ground-truth edit f3464b75 --text "Resume playing"

# Force recalculate WER with updated ground truth
uv run stt-benchmark wer --services deepgram --force-recalculate
```

This deletes existing metrics and regenerates with new ground truth.

### Testing on Test Database

When running experimental benchmarks with `--test` flag:

```bash
# 1. Run test benchmarks
uv run stt-benchmark run --test --services deepgram --limit 100

# 2. Import ground truth to test database
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl --test

# 3. Calculate WER on test database
uv run stt-benchmark wer --test

# 4. View test results
uv run stt-benchmark report --test
```

**Important:** Test database requires separate ground truth import. It does not share ground truth with the main database.

### Filtering by Model

When a service supports multiple models:

```bash
# Calculate WER for specific model only
uv run stt-benchmark wer --services deepgram --model nova-2
```

Sources: [docs/cli.md:337-350](), [docs/cli.md:553-576](), [docs/analysis.md:140-144]()

---

## Troubleshooting

### "No ground truth for sample"

**Cause:** Sample has benchmark results but no ground truth entry.

**Solutions:**
```bash
# Check ground truth coverage
sqlite3 stt_benchmark_data/results.db \
  "SELECT COUNT(*) FROM ground_truths;"

# Generate missing ground truth
uv run stt-benchmark ground-truth

# Or import from JSONL
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/<run_id>.jsonl
```

### "API key not set"

**Cause:** `ANTHROPIC_API_KEY` not configured.

**Solution:**
```bash
# Check .env file
grep ANTHROPIC_API_KEY .env

# Add key if missing
echo "ANTHROPIC_API_KEY=sk-ant-..." >> .env
```

### High WER on Known-Good Service

**Investigation steps:**

1. **Check sample distribution:**
```bash
# View worst samples
uv run stt-benchmark report --service deepgram --errors 10
```

2. **Review Claude reasoning:**
```sql
SELECT claude_reasoning 
FROM semantic_wer_traces 
WHERE service_name = 'deepgram' 
  AND sample_id = '<sample_id>';
```

3. **Verify ground truth quality:**
```bash
# Listen to audio and review ground truth
uv run stt-benchmark ground-truth review <run_id>
```

4. **Check for ground truth errors:**
If many samples show high WER, ground truth may be incorrect. Use `ground-truth edit` to correct specific samples, then `--force-recalculate`.

### Test Database Shows No WER Data

**Cause:** Ground truth not imported to test database.

**Solution:**
```bash
# Import ground truth to test database (note --test flag)
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/<run_id>.jsonl --test

# Then calculate WER
uv run stt-benchmark wer --test
```

Sources: [docs/analysis.md:269-297](), [docs/cli.md:553-576]()

---

## Performance Characteristics

**Typical runtime:** ~30-60 seconds per 100 samples per service

**Factors affecting performance:**
- Claude API latency (~500ms per sample)
- Text length (longer transcriptions take more tokens)
- Network conditions
- Concurrent processing (implementation-specific)

**Cost considerations:**
- Each WER calculation requires one Claude API call
- Claude 3.5 Sonnet pricing: ~$3 per million input tokens, ~$15 per million output tokens
- Average sample: ~100 input tokens, ~50 output tokens
- Estimated cost: ~$0.50 per 1000 samples

**Optimization strategies:**
- Use `--services` to calculate WER for specific services only
- Skip recalculation unless ground truth changed (default behavior)
- Batch processing (if implemented in code)

Sources: [docs/analysis.md:152-153]()

---

## Related Commands

- **[run](#3.2)** - Generate STT transcriptions required as input for WER calculation
- **[ground-truth](#3.3)** - Generate reference transcriptions required for WER comparison
- **[report](#3.5)** - View WER metrics in formatted tables and detailed reports
- **[export](#3.6)** - Export WER results with full data for provider verification

**Workflow dependency:**
```
download → run → ground-truth → wer → report
```

The `wer` command requires both `run` (for STT transcriptions) and `ground-truth` (for references) to have been executed successfully.

Sources: [docs/cli.md:1-21](), [docs/analysis.md:1-13]()

---

# Page: report

# report

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



The `report` command generates analysis reports from benchmark results, providing both comparative overviews across all STT services and detailed per-sample analysis for individual services. This command is the primary tool for interpreting TTFS latency and Semantic WER accuracy data after running benchmarks.

**Related commands:** For generating the data that report analyzes, see [run](#3.2) for TTFS measurements and [wer](#3.4) for accuracy calculations. For exporting provider-specific verification packages, see [export](#3.6).

---

## Command Overview

```bash
uv run stt-benchmark report [OPTIONS]
```

### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-s, --service` | TEXT | - | Generate detailed report for a specific service (omit for comparison table) |
| `-o, --output` | TEXT | stt_benchmark_data | Output directory for report files |
| `-m, --model` | TEXT | - | Filter results to a specific model name |
| `-e, --errors` | INT | - | Display N worst-performing samples (requires `--service`) |
| `-t, --test` | BOOL | False | Query test database (`test_results.db`) instead of main database |

**Sources:** [docs/cli.md:369-405]()

---

## Operating Modes

The `report` command operates in two distinct modes depending on whether the `--service` option is specified.

```mermaid
graph TB
    CLI["stt-benchmark report"]
    
    CheckService{"--service<br/>specified?"}
    
    CompMode["Comparison Mode"]
    DetailMode["Detailed Report Mode"]
    
    QueryAll["Query all services<br/>from database"]
    QueryOne["Query single service<br/>from database"]
    
    AggStats["Calculate aggregate statistics<br/>per service"]
    DetailStats["Calculate detailed statistics<br/>per sample"]
    
    TableOutput["Print comparison table<br/>to console"]
    FileOutputs["Generate report files:<br/>- validation_summary.txt<br/>- validation_full.csv"]
    
    CLI --> CheckService
    CheckService -->|No| CompMode
    CheckService -->|Yes| DetailMode
    
    CompMode --> QueryAll
    DetailMode --> QueryOne
    
    QueryAll --> AggStats
    QueryOne --> DetailStats
    
    AggStats --> TableOutput
    DetailStats --> FileOutputs
    
    style CompMode fill:#f9f9f9
    style DetailMode fill:#f9f9f9
```

**Comparison Mode vs Detailed Report Mode Decision Flow**

**Sources:** [docs/cli.md:374-422](), [src/stt_benchmark/cli/report.py]()

---

### Comparison Mode

When invoked without `--service`, the command generates a console table comparing all services with benchmark results.

```bash
# Show comparison table
uv run stt-benchmark report

# Compare services from test database
uv run stt-benchmark report --test
```

#### Comparison Table Columns

| Column | Description |
|--------|-------------|
| **Service** | Service name (e.g., `deepgram`, `assemblyai`) |
| **Transcripts** | `success/total (percentage)` - Samples with successful transcriptions |
| **Perfect** | Percentage of samples with 0% WER (perfect transcriptions) |
| **WER Mean** | Arithmetic mean of WER across all samples |
| **Pooled WER** | Weighted WER: `total_errors / total_reference_words` |
| **TTFS Median** | 50th percentile TTFS latency |
| **TTFS P95** | 95th percentile TTFS latency |
| **TTFS P99** | 99th percentile TTFS latency |

#### Example Output

```
                                        Service Comparison
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┓
┃ Service    ┃        Transcripts ┃ Perfect ┃ WER Mean ┃ Pooled WER ┃ TTFS Median ┃ TTFS P95 ┃ TTFS P99 ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━┩
│ deepgram   │ 1000/1000 (100.0%) │   76.5% │    1.71% │      1.62% │       247ms │    298ms │    326ms │
│ assemblyai │   998/1000 (99.8%) │   66.8% │    3.49% │      3.49% │       256ms │    362ms │    417ms │
│ azure      │ 1000/1000 (100.0%) │   82.9% │    1.21% │      1.18% │      1016ms │   1345ms │   1791ms │
└────────────┴────────────────────┴─────────┴──────────┴────────────┴─────────────┴──────────┴──────────┘
```

**Sources:** [README.md:9-20](), [docs/cli.md:408-417](), [docs/analysis.md:158-174]()

---

### Detailed Report Mode

When invoked with `--service`, the command generates comprehensive analysis files for a single service.

```bash
# Generate detailed report
uv run stt-benchmark report --service deepgram

# Show 10 worst-performing samples
uv run stt-benchmark report --service deepgram --errors 10

# Custom output directory
uv run stt-benchmark report --service deepgram --output ./reports
```

#### Generated Files

| File | Content |
|------|---------|
| `validation_summary.txt` | Aggregate statistics, distribution analysis, outlier identification |
| `validation_full.csv` | Complete per-sample data with all metrics |

**Sources:** [docs/cli.md:419-422](), [docs/analysis.md:181-185]()

---

## Report Data Flow

```mermaid
graph TB
    subgraph "Database Tables"
        Samples[("samples<br/>(audio metadata)")]
        BenchResults[("benchmark_results<br/>(TTFS, transcription)")]
        GroundTruth[("ground_truths<br/>(reference text)")]
        WERMetrics[("wer_metrics<br/>(accuracy scores)")]
    end
    
    subgraph "Query Layer"
        DBQuery["DatabaseService<br/>query methods"]
    end
    
    subgraph "Analysis Engine"
        ServiceAgg["aggregate_service_metrics()<br/>Group by service"]
        StatsCalc["calculate_statistics()<br/>Mean, median, percentiles"]
        PooledWER["calculate_pooled_wer()<br/>Weighted error rate"]
        DetailAnalysis["analyze_sample_details()<br/>Per-sample breakdown"]
    end
    
    subgraph "Output Generators"
        TableFormatter["rich.Table<br/>Console output"]
        SummaryWriter["write_validation_summary()<br/>Text file"]
        CSVWriter["write_validation_csv()<br/>CSV export"]
    end
    
    subgraph "Output Files"
        Console["Console Table"]
        Summary["validation_summary.txt"]
        FullCSV["validation_full.csv"]
    end
    
    Samples --> DBQuery
    BenchResults --> DBQuery
    GroundTruth --> DBQuery
    WERMetrics --> DBQuery
    
    DBQuery --> ServiceAgg
    ServiceAgg --> StatsCalc
    ServiceAgg --> PooledWER
    
    DBQuery --> DetailAnalysis
    
    StatsCalc --> TableFormatter
    PooledWER --> TableFormatter
    
    DetailAnalysis --> SummaryWriter
    DetailAnalysis --> CSVWriter
    
    TableFormatter --> Console
    SummaryWriter --> Summary
    CSVWriter --> FullCSV
    
    style Samples fill:#f9f9f9
    style BenchResults fill:#f9f9f9
    style GroundTruth fill:#f9f9f9
    style WERMetrics fill:#f9f9f9
```

**Report Command Data Flow from Database to Output**

**Sources:** [src/stt_benchmark/storage/database.py](), [src/stt_benchmark/analysis/]()

---

## Statistics Calculation

```mermaid
graph TB
    subgraph "Input Data"
        RawResults["Raw Results<br/>List[BenchmarkResult]"]
    end
    
    subgraph "TTFS Statistics Pipeline"
        ExtractTTFS["Extract ttfb_seconds<br/>Filter out NULL errors"]
        SortTTFS["Sort latencies<br/>ascending order"]
        CalcTTFS["Calculate percentiles:<br/>• Median (P50)<br/>• P95<br/>• P99"]
    end
    
    subgraph "WER Statistics Pipeline"
        ExtractWER["Extract wer values<br/>from wer_metrics"]
        CalcMeanWER["Calculate mean:<br/>sum(wer) / count"]
        
        CalcPooledWER["Calculate pooled WER:<br/>sum(errors) / sum(ref_words)"]
        
        SubErrors["substitutions"]
        DelErrors["deletions"]
        InsErrors["insertions"]
        RefWords["reference_words"]
        
        SumErrors["total_errors = <br/>sum(sub + del + ins)"]
        SumWords["total_words = <br/>sum(reference_words)"]
        
        PooledFormula["pooled_wer = <br/>total_errors / total_words"]
    end
    
    subgraph "Success Rate Pipeline"
        CountTotal["total_samples = <br/>count(all results)"]
        CountSuccess["success_count = <br/>count(error IS NULL)"]
        CalcRate["success_rate = <br/>success_count / total_samples"]
    end
    
    subgraph "Perfect Transcripts"
        CountPerfect["perfect_count = <br/>count(wer == 0)"]
        CalcPerfectRate["perfect_rate = <br/>perfect_count / success_count"]
    end
    
    subgraph "Output Metrics"
        CompTable["Service Comparison Table"]
    end
    
    RawResults --> ExtractTTFS
    RawResults --> CountTotal
    
    ExtractTTFS --> SortTTFS --> CalcTTFS
    
    RawResults --> ExtractWER
    ExtractWER --> CalcMeanWER
    
    ExtractWER --> SubErrors
    ExtractWER --> DelErrors
    ExtractWER --> InsErrors
    ExtractWER --> RefWords
    
    SubErrors --> SumErrors
    DelErrors --> SumErrors
    InsErrors --> SumErrors
    RefWords --> SumWords
    
    SumErrors --> PooledFormula
    SumWords --> PooledFormula
    PooledFormula --> CalcPooledWER
    
    CountTotal --> CalcRate
    CountSuccess --> CalcRate
    
    CountSuccess --> CalcPerfectRate
    CountPerfect --> CalcPerfectRate
    
    CalcTTFS --> CompTable
    CalcMeanWER --> CompTable
    CalcPooledWER --> CompTable
    CalcRate --> CompTable
    CalcPerfectRate --> CompTable
    
    style CompTable fill:#f9f9f9
```

**Statistics Aggregation Pipeline**

**Sources:** [src/stt_benchmark/analysis/statistics.py]()

---

## Interpreting Results

### TTFS Latency Metrics

**Median (P50)** represents typical latency under normal conditions. This is useful for understanding average-case performance.

**P95** is the critical metric for production voice agents. It represents the worst 5% of interactions. Even occasional high latency can break conversational flow, making P95 more important than median for user experience.

**P99** captures worst-case scenarios and helps identify tail latency issues.

| TTFS Range | Assessment | Use Case |
|------------|------------|----------|
| < 300ms | Excellent | Real-time conversational agents |
| 300-500ms | Good | Interactive voice applications |
| 500-800ms | Fair | Asynchronous voice workflows |
| > 800ms | Poor | May cause noticeable conversation delays |

**Sources:** [README.md:32-34](), [docs/analysis.md:240-248]()

---

### WER Accuracy Metrics

**WER Mean** is the arithmetic average across all samples. Sensitive to outliers.

**Pooled WER** is a weighted average: `total_errors / total_reference_words`. This gives more weight to longer utterances and is more stable with small sample sizes. Pooled WER is generally the preferred metric for overall accuracy assessment.

**Perfect Rate** shows the percentage of samples with 0% WER, indicating the service's ability to achieve flawless transcription.

| WER Range | Assessment | Use Case |
|-----------|------------|----------|
| < 3% | Excellent | Mission-critical applications |
| 3-5% | Good | General voice agents |
| 5-10% | Fair | Non-critical use cases |
| > 10% | Poor | Not recommended for production |

**Sources:** [README.md:42-43](), [docs/analysis.md:249-264]()

---

## Worst Samples Analysis

The `--errors` option displays the N samples with the highest WER, helping identify:

- Audio quality issues (background noise, poor recording)
- Speech patterns that cause problems (accents, speed)
- Potential ground truth errors requiring correction
- Service-specific failure modes

```bash
# Show 10 worst samples for deepgram
uv run stt-benchmark report --service deepgram --errors 10
```

This output includes:
- Sample ID for reference
- Ground truth transcription
- Service transcription
- WER percentage
- Error breakdown (substitutions, deletions, insertions)

**Sources:** [docs/cli.md:384-397](), [docs/analysis.md:187-197]()

---

## Database Query Pattern

```mermaid
graph LR
    subgraph "CLI Entry Point"
        ReportCmd["report_command()<br/>src/stt_benchmark/cli/report.py"]
    end
    
    subgraph "Service Layer"
        GetDB["get_database()<br/>Factory function"]
        DBService["DatabaseService<br/>storage/database.py"]
    end
    
    subgraph "Query Methods"
        GetResults["get_benchmark_results()<br/>service filter"]
        GetMetrics["get_wer_metrics()<br/>join with results"]
        GetSamples["get_samples()<br/>metadata lookup"]
    end
    
    subgraph "Analysis Functions"
        CompMode["generate_comparison_table()<br/>analysis/report.py"]
        DetailMode["generate_detailed_report()<br/>analysis/report.py"]
    end
    
    subgraph "Database Files"
        MainDB[("results.db")]
        TestDB[("test_results.db")]
    end
    
    ReportCmd --> GetDB
    
    GetDB -->|--test flag| TestDB
    GetDB -->|default| MainDB
    
    GetDB --> DBService
    
    DBService --> GetResults
    DBService --> GetMetrics
    DBService --> GetSamples
    
    GetResults --> CompMode
    GetMetrics --> CompMode
    
    GetResults --> DetailMode
    GetMetrics --> DetailMode
    GetSamples --> DetailMode
    
    style ReportCmd fill:#f9f9f9
    style MainDB fill:#f9f9f9
    style TestDB fill:#f9f9f9
```

**Code Entity Flow for Report Command**

**Sources:** [src/stt_benchmark/cli/report.py](), [src/stt_benchmark/storage/database.py]()

---

## Common Usage Patterns

### Quick Service Comparison

```bash
# View all services at a glance
uv run stt-benchmark report
```

Use this to identify which services offer the best latency/accuracy trade-off for your requirements.

---

### Deep Dive Analysis

```bash
# Generate comprehensive report
uv run stt-benchmark report --service deepgram

# Examine problematic samples
uv run stt-benchmark report --service deepgram --errors 20
```

Use this workflow to:
1. Review `validation_summary.txt` for statistical overview
2. Identify outliers and distribution patterns
3. Examine worst-performing samples
4. Cross-reference with ground truth for quality issues

**Sources:** [docs/analysis.md:157-197]()

---

### Test Database Verification

```bash
# Run test benchmark
uv run stt-benchmark run --test --services deepgram --limit 10

# Import ground truth to test DB
uv run stt-benchmark ground-truth import path/to/run.jsonl --test

# Calculate test WER
uv run stt-benchmark wer --test

# View test results
uv run stt-benchmark report --test
```

This pattern is essential for validating service configurations before committing to full production benchmarks.

**Sources:** [docs/cli.md:531-576]()

---

### Model Comparison

```bash
# Compare different models of the same service
uv run stt-benchmark run --services deepgram --model nova-2
uv run stt-benchmark run --services deepgram --model nova-3

# Filter reports by model
uv run stt-benchmark report --service deepgram --model nova-2
uv run stt-benchmark report --service deepgram --model nova-3
```

**Sources:** [docs/cli.md:383-400]()

---

## Output File Formats

### validation_summary.txt Structure

```
Service: deepgram
Model: nova-2
Total Samples: 1000
Successful Transcriptions: 998 (99.8%)

=== WER Statistics ===
Mean WER: 1.71%
Median WER: 0.54%
Pooled WER: 1.62%
Perfect Transcripts: 765 (76.5%)

=== TTFS Statistics ===
Median: 247ms
P95: 298ms
P99: 326ms
Mean: 256ms

=== Distribution by Duration ===
< 5s: 234 samples, WER: 1.2%, TTFS P95: 280ms
5-10s: 512 samples, WER: 1.8%, TTFS P95: 305ms
10-15s: 252 samples, WER: 2.1%, TTFS P95: 315ms

=== Outliers (WER > 10%) ===
[List of problematic samples]
```

**Sources:** [docs/cli.md:420-421]()

---

### validation_full.csv Columns

| Column | Description |
|--------|-------------|
| `sample_id` | Unique sample identifier |
| `audio_duration_seconds` | Sample duration |
| `ground_truth` | Reference transcription |
| `transcription` | Service output |
| `wer` | Semantic Word Error Rate |
| `substitutions` | Word substitution count |
| `deletions` | Word deletion count |
| `insertions` | Word insertion count |
| `reference_words` | Total words in ground truth |
| `ttfb_seconds` | Time To Final Segment latency |
| `error` | Error message (if transcription failed) |

This CSV format enables custom analysis in spreadsheet tools or data analysis frameworks.

**Sources:** [docs/cli.md:420-421]()

---

## Implementation Notes

### Rich Table Rendering

The comparison table uses the `rich` library for formatted console output with aligned columns and Unicode box drawing characters.

**Sources:** [src/stt_benchmark/cli/report.py]()

---

### Database Abstraction

The command never directly queries SQLite. It uses `DatabaseService` methods that return typed objects (`BenchmarkResult`, `WERMetrics`, `Sample`), maintaining clean separation between storage and presentation layers.

**Sources:** [src/stt_benchmark/storage/database.py]()

---

### Percentile Calculation

TTFS percentiles are calculated using NumPy's `percentile()` function after sorting valid (non-error) latency measurements. The implementation handles edge cases like empty result sets gracefully.

**Sources:** [src/stt_benchmark/analysis/statistics.py]()

---

## Related Operations

For visualizing the latency vs accuracy trade-off, see the Pareto frontier plot generation described in [7.3](#7.3).

For exporting provider-specific verification packages with similar data, see [export](#3.6).

For understanding how to improve results through ground truth refinement, see [6.2](#6.2).

---

# Page: export

# export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cli.md](docs/cli.md)
- [src/stt_benchmark/cli/export.py](src/stt_benchmark/cli/export.py)

</details>



The `export` command generates verification packages for STT service providers, allowing them to independently verify benchmark results. This command extracts all data for a specific service—including ground truth, transcriptions, WER metrics, and sample metadata—and packages it into CSV/JSON files with verification instructions.

For running benchmarks, see [run](#3.2). For calculating WER metrics that feed into exports, see [wer](#3.4). For generating reports across all services, see [report](#3.5).

---

## Purpose and Use Case

The `export` command serves a specific transparency and verification need: when providers question benchmark results, they need access to the exact data used to calculate their service's metrics without exposing competitor data. This command creates isolated data packages containing:

- Audio sample metadata (duration, dataset index)
- Ground truth transcriptions (what the audio should say)
- Service transcriptions (what the provider's service returned)
- WER calculation details (substitutions, deletions, insertions)
- TTFS latency measurements

This allows providers to verify transcriptions against their logs, validate ground truth accuracy, recalculate WER using their own methodology, and identify specific samples for discussion.

**Sources:** [src/stt_benchmark/cli/export.py:62-71](), [docs/cli.md:426-500]()

---

## Command Syntax

```bash
uv run stt-benchmark export [OPTIONS]
```

### Required Options

| Option | Type | Description |
|--------|------|-------------|
| `-s, --service` | TEXT | Service name to export (required) |

### Optional Arguments

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-o, --output` | TEXT | `./export_{service}` | Output directory path |
| `-m, --model` | TEXT | - | Filter by model name |
| `-f, --format` | TEXT | `all` | Export format: `csv`, `json`, or `all` |
| `-t, --test` | BOOL | False | Export from test database instead of main |

### Examples

```bash
# Export all data for deepgram (default format: csv + json + README)
uv run stt-benchmark export -s deepgram

# Export to specific directory
uv run stt-benchmark export -s deepgram -o ./deepgram_verification

# Export only CSV format
uv run stt-benchmark export -s deepgram --format csv

# Export for specific model
uv run stt-benchmark export -s deepgram --model nova-3

# Export from test database
uv run stt-benchmark export -s deepgram --test
```

**Sources:** [src/stt_benchmark/cli/export.py:30-61](), [docs/cli.md:426-460]()

---

## Export Data Flow

```mermaid
graph TB
    subgraph "Input: CLI Arguments"
        ServiceArg["--service<br/>(required)"]
        ModelArg["--model<br/>(optional filter)"]
        FormatArg["--format<br/>(csv/json/all)"]
        TestFlag["--test<br/>(database selection)"]
    end
    
    subgraph "Database Selection"
        GetConfig["get_config()"]
        MainDB["results.db"]
        TestDB["test_results.db"]
    end
    
    subgraph "Data Extraction"
        InitDB["Database.initialize()"]
        GetReportData["get_report_data()<br/>(service, model)"]
        GetSamples["get_all_samples()"]
        BuildRecords["Build export records<br/>with joined data"]
    end
    
    subgraph "Export Records Structure"
        Record["Export Record:<br/>• sample_id<br/>• dataset_index<br/>• audio_duration<br/>• ground_truth<br/>• transcription<br/>• normalized texts<br/>• WER metrics<br/>• TTFS latency"]
    end
    
    subgraph "File Generation"
        ExportCSV["_export_csv()<br/>DictWriter"]
        ExportJSON["_export_json()<br/>with metadata"]
        ExportREADME["_export_readme()<br/>verification guide"]
    end
    
    subgraph "Output Files"
        CSVFile["{service}_results.csv"]
        JSONFile["{service}_results.json"]
        READMEFile["README.md"]
    end
    
    ServiceArg --> GetReportData
    ModelArg --> GetReportData
    TestFlag --> GetConfig
    GetConfig --> TestDB
    GetConfig --> MainDB
    
    TestFlag -.->|False| MainDB
    TestFlag -.->|True| TestDB
    
    InitDB --> GetReportData
    InitDB --> GetSamples
    
    GetReportData --> BuildRecords
    GetSamples --> BuildRecords
    
    BuildRecords --> Record
    
    FormatArg -.->|csv or all| ExportCSV
    FormatArg -.->|json or all| ExportJSON
    FormatArg -.->|all| ExportREADME
    
    Record --> ExportCSV
    Record --> ExportJSON
    
    ExportCSV --> CSVFile
    ExportJSON --> JSONFile
    ExportREADME --> READMEFile
```

**Export Data Flow and File Generation**

The export process follows a linear pipeline: parse arguments → select database → extract joined data → build export records → generate output files. The `--test` flag determines database selection, while `--format` controls which output files are generated.

**Sources:** [src/stt_benchmark/cli/export.py:94-166](), [src/stt_benchmark/cli/export.py:73-92]()

---

## Database Query and Record Building

The export command performs a two-stage data extraction:

### Stage 1: Report Data Extraction

```mermaid
graph LR
    subgraph "Database Tables"
        Samples["samples table"]
        BenchmarkResults["benchmark_results table"]
        GroundTruths["ground_truths table"]
        WERMetrics["wer_metrics table"]
    end
    
    subgraph "Query Method"
        GetReportData["get_report_data()<br/>(service_name, model_name)"]
    end
    
    subgraph "Joined Data"
        ReportRow["Report Row:<br/>• sample_id<br/>• duration<br/>• ground_truth<br/>• transcription<br/>• normalized_reference<br/>• normalized_hypothesis<br/>• wer, subs, dels, ins<br/>• ref_words<br/>• ttfb"]
    end
    
    Samples --> GetReportData
    BenchmarkResults --> GetReportData
    GroundTruths --> GetReportData
    WERMetrics --> GetReportData
    
    GetReportData --> ReportRow
```

**Database Query Structure**

The `get_report_data()` method performs a multi-table join filtered by service name and optional model name, returning all data needed for export.

**Sources:** [src/stt_benchmark/cli/export.py:106-111]()

### Stage 2: Sample Metadata Enrichment

The export adds additional sample metadata not included in the report data:

```mermaid
graph TB
    ReportData["report_data list<br/>(from get_report_data)"]
    GetSamples["get_all_samples()"]
    SampleMap["sample_map dict<br/>sample_id → Sample"]
    
    BuildLoop["For each report row:<br/>lookup sample_map[sample_id]"]
    
    ExportRecord["Export Record:<br/>• All report data<br/>+ dataset_index<br/>(from Sample model)"]
    
    GetSamples --> SampleMap
    ReportData --> BuildLoop
    SampleMap --> BuildLoop
    BuildLoop --> ExportRecord
```

**Sample Metadata Enrichment**

The `dataset_index` field is added by joining with the `samples` table, allowing providers to locate the exact audio file in the source HuggingFace dataset.

**Sources:** [src/stt_benchmark/cli/export.py:113-137]()

---

## Output File Formats

### CSV Export Structure

The CSV export uses Python's `csv.DictWriter` to generate a flat table with all fields:

| Field | Type | Description |
|-------|------|-------------|
| `sample_id` | STRING | Unique identifier (hash of audio) |
| `dataset_index` | INTEGER | Index in `pipecat-ai/smart-turn-data-v3.1-train` |
| `audio_duration_seconds` | FLOAT | Sample duration |
| `ground_truth` | STRING | Reference transcription |
| `transcription` | STRING | Service output |
| `normalized_reference` | STRING | Normalized ground truth for WER |
| `normalized_hypothesis` | STRING | Normalized transcription for WER |
| `wer` | FLOAT | Word Error Rate (0.0-1.0) |
| `substitutions` | INTEGER | Substitution errors |
| `deletions` | INTEGER | Deletion errors |
| `insertions` | INTEGER | Insertion errors |
| `reference_words` | INTEGER | Total words in reference |
| `ttfb_seconds` | FLOAT | Time to first byte (TTFS latency) |

**Sources:** [src/stt_benchmark/cli/export.py:168-178](), [docs/cli.md:473-489]()

### JSON Export Structure

The JSON export wraps records in a metadata envelope:

```json
{
  "metadata": {
    "service": "deepgram",
    "model": "nova-3",
    "sample_count": 1000,
    "dataset": "pipecat-ai/smart-turn-data-v3.1-train",
    "notes": "WER is semantic WER - only errors that affect LLM understanding"
  },
  "results": [
    {
      "sample_id": "f3464b75",
      "dataset_index": 42,
      "audio_duration_seconds": 8.3,
      "ground_truth": "Resume playing",
      "transcription": "Resume playing",
      "normalized_reference": "resume playing",
      "normalized_hypothesis": "resume playing",
      "wer": 0.0,
      "substitutions": 0,
      "deletions": 0,
      "insertions": 0,
      "reference_words": 2,
      "ttfb_seconds": 0.247
    }
    // ... more results
  ]
}
```

**Sources:** [src/stt_benchmark/cli/export.py:180-200]()

### README Export

The README file provides verification instructions and methodology documentation. It includes:

- Service and model identification
- Data field descriptions
- Semantic WER methodology explanation
- Step-by-step verification instructions
- Instructions for accessing source audio via HuggingFace

**Sources:** [src/stt_benchmark/cli/export.py:202-282]()

---

## Output Directory Structure

```mermaid
graph TB
    OutputDir["./export_deepgram/<br/>(or custom --output path)"]
    
    CSVFile["deepgram_results.csv<br/>(DictWriter format)"]
    JSONFile["deepgram_results.json<br/>(metadata + results)"]
    READMEFile["README.md<br/>(verification guide)"]
    
    OutputDir --> CSVFile
    OutputDir --> JSONFile
    OutputDir --> READMEFile
    
    CSVNote["All records as flat table"]
    JSONNote["Structured with metadata envelope"]
    READMENote["Provider verification instructions"]
    
    CSVFile -.-> CSVNote
    JSONFile -.-> JSONNote
    READMEFile -.-> READMENote
```

**Export Directory Layout**

The directory is created via `output_dir.mkdir(parents=True, exist_ok=True)` and contains up to three files depending on the `--format` option.

**Sources:** [src/stt_benchmark/cli/export.py:141-159]()

---

## Provider Verification Workflow

```mermaid
graph TB
    Export["Export Package<br/>(CSV + JSON + README)"]
    
    subgraph "Provider Verification Steps"
        Step1["1. Verify Transcriptions<br/>Compare against service logs<br/>using sample_id"]
        Step2["2. Validate Ground Truth<br/>Listen to audio samples<br/>via HuggingFace dataset"]
        Step3["3. Recalculate WER<br/>Use normalized texts<br/>with own methodology"]
        Step4["4. Identify Disputes<br/>Note specific sample_id<br/>for discussion"]
    end
    
    subgraph "Data Access"
        TranscriptionField["transcription field<br/>(what service returned)"]
        GroundTruthField["ground_truth field<br/>(reference text)"]
        NormalizedTexts["normalized_reference<br/>normalized_hypothesis"]
        DatasetAccess["HuggingFace dataset<br/>pipecat-ai/smart-turn-data"]
    end
    
    Export --> Step1
    Export --> Step2
    Export --> Step3
    Export --> Step4
    
    TranscriptionField --> Step1
    GroundTruthField --> Step2
    DatasetAccess --> Step2
    NormalizedTexts --> Step3
```

**Provider Verification Process**

The export package enables independent verification by providing all inputs (audio, ground truth) and outputs (transcriptions, WER calculations) without exposing competitor data.

**Sources:** [docs/cli.md:491-500](), [src/stt_benchmark/cli/export.py:161-166]()

---

## Implementation Details

### Service Name Parsing

The command uses `parse_service_name()` to validate and normalize service names:

```python
def parse_service(service: str) -> ServiceName:
    """Parse a single service name."""
    try:
        return parse_service_name(service)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1) from None
```

**Sources:** [src/stt_benchmark/cli/export.py:20-27]()

### Database Selection Logic

The `--test` flag controls which database is queried:

```python
db_path = None
if test:
    config = get_config()
    db_path = config.data_dir / "test_results.db"
```

If `db_path` is `None`, the `Database` class defaults to `results.db`. This follows the same pattern used by other commands.

**Sources:** [src/stt_benchmark/cli/export.py:81-85]()

### Async Execution

The export command uses `asyncio.run()` to execute the async `_export_data()` function:

```python
asyncio.run(_export_data(service_name, model, output_dir, format, db_path))
```

This is necessary because the `Database` class uses async methods for all queries.

**Sources:** [src/stt_benchmark/cli/export.py:91](), [src/stt_benchmark/cli/export.py:94-166]()

---

## Field Mapping Table

The following table shows how database fields map to export record fields:

| Database Source | Field Name | Export Record Field |
|-----------------|------------|---------------------|
| `samples` table | `sample_id` | `sample_id` |
| `samples` table | `dataset_index` | `dataset_index` |
| `samples` table | `duration` | `audio_duration_seconds` |
| `ground_truths` table | `transcription` | `ground_truth` |
| `benchmark_results` table | `transcription` | `transcription` |
| `wer_metrics` table | `normalized_reference` | `normalized_reference` |
| `wer_metrics` table | `normalized_hypothesis` | `normalized_hypothesis` |
| `wer_metrics` table | `wer` | `wer` |
| `wer_metrics` table | `substitutions` | `substitutions` |
| `wer_metrics` table | `deletions` | `deletions` |
| `wer_metrics` table | `insertions` | `insertions` |
| `wer_metrics` table | `reference_words` | `reference_words` |
| `benchmark_results` table | `ttfb_seconds` | `ttfb_seconds` |

**Sources:** [src/stt_benchmark/cli/export.py:118-136]()

---

## Key Design Decisions

### Why Separate Export Command?

The export functionality is isolated from the `report` command because:

1. **Different audience**: Exports are for external providers; reports are for internal analysis
2. **Data isolation**: Exports contain only single-service data; reports compare multiple services
3. **Format requirements**: Exports need machine-readable formats (CSV/JSON); reports use human-readable tables
4. **Verification focus**: Exports include raw transcriptions and normalized texts for recalculation

### Why Include Normalized Texts?

Both `normalized_reference` and `normalized_hypothesis` are included so providers can:

- Understand exactly what text was compared during WER calculation
- Recalculate WER using their own tools
- Verify that normalization (punctuation removal, lowercasing, etc.) was applied consistently

### Why Generate README?

The README serves as self-documenting evidence, explaining:

- What semantic WER measures (vs traditional WER)
- How to access the source audio
- Step-by-step verification instructions
- Contact information for disputes

This reduces back-and-forth communication when providers have questions.

**Sources:** [src/stt_benchmark/cli/export.py:202-282](), [docs/cli.md:491-500]()

---

## Common Usage Patterns

### Standard Provider Verification

```bash
# Generate complete verification package
uv run stt-benchmark export -s deepgram

# Send the export_deepgram/ directory to the provider
# They can verify transcriptions and recalculate WER
```

### Model-Specific Export

```bash
# Export only results for a specific model
uv run stt-benchmark export -s deepgram --model nova-3

# Useful when benchmarking multiple models from same provider
```

### Test Database Export

```bash
# Export test run results for debugging
uv run stt-benchmark export -s deepgram --test

# Verify test configurations before production runs
```

### CSV-Only Export (for Excel/Sheets)

```bash
# Generate only CSV file (no JSON/README)
uv run stt-benchmark export -s deepgram --format csv

# Easier to share with non-technical stakeholders
```

**Sources:** [docs/cli.md:444-460]()

---

# Page: TTFS Measurement Deep Dive

# TTFS Measurement Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/measuring-ttfs.md](docs/measuring-ttfs.md)
- [src/stt_benchmark/cli/benchmark.py](src/stt_benchmark/cli/benchmark.py)

</details>



This document provides a technical deep dive into how TTFS (Time To Final Segment) latency is measured in the STT Benchmark system. It covers the measurement methodology, the Pipecat integration architecture, and the implementation details.

For information about interpreting TTFS results and understanding latency percentiles, see [Interpreting TTFS Metrics](#4.2). For guidance on using TTFS measurements in production Pipecat voice agents, see [Pipecat Integration](#4.3).

## What is TTFS?

**TTFS (Time To Final Segment)** measures the time from when a user stops speaking to when the final transcription segment is received from the STT service. This is fundamentally different from typical request/response latency measurement.

### Why Traditional Latency Measurement Doesn't Apply

For discrete services like LLMs or TTS, latency is straightforward:
- **Request sent** → **Response received** = latency

For streaming STT services, there is no discrete request:
- Audio streams continuously to the STT service
- The service emits multiple partial `TranscriptionFrame` objects over time
- There is no clear "request" timestamp to measure from

The TTFS measurement solves this by anchoring to **when the user actually stopped speaking** as determined by VAD (Voice Activity Detection).

### Why TTFS Matters for Voice Agents

In a conversational voice agent pipeline, the agent cannot respond until it has the complete user utterance transcribed. TTFS directly determines how long the agent must wait before it can begin LLM inference and TTS generation. Lower TTFS means more natural, responsive conversations.

**Sources:** [README.md:98-128](), [docs/measuring-ttfs.md:42-53]()

## Measurement Architecture

The TTFS measurement system is built on the Pipecat framework and uses the observer pattern to capture timing data and transcription output.

### Component Overview

```mermaid
graph TB
    subgraph "BenchmarkRunner"
        Runner["BenchmarkRunner<br/>(vad_stop_secs)"]
    end
    
    subgraph "PipelineTask"
        Pipeline["PipelineTask<br/>Orchestrates execution"]
        Transport["SyntheticInput<br/>Transport"]
        VAD["Silero VAD<br/>Speech detection"]
        STT["STTService<br/>(Pipecat abstraction)"]
        
        MetricsObs["MetricsCollector<br/>Observer"]
        TranscriptObs["TranscriptionCollector<br/>Observer"]
    end
    
    subgraph "External Service"
        API["STT Provider API<br/>(Deepgram, OpenAI, etc.)"]
    end
    
    subgraph "Data Storage"
        DB["Database<br/>benchmark_results table"]
    end
    
    Runner -->|"Creates"| Pipeline
    Runner -->|"Attaches"| MetricsObs
    Runner -->|"Attaches"| TranscriptObs
    
    Pipeline -->|"Contains"| Transport
    Pipeline -->|"Contains"| VAD
    Pipeline -->|"Contains"| STT
    
    Transport -->|"PCM audio"| VAD
    Transport -->|"PCM audio"| STT
    
    VAD -->|"VADUserStoppedSpeakingFrame"| MetricsObs
    STT -->|"TranscriptionFrame(s)"| TranscriptObs
    STT -->|"Audio stream"| API
    API -->|"Transcription segments"| STT
    
    MetricsObs -->|"Computes TTFS"| DB
    TranscriptObs -->|"Stores transcription"| DB
```

**Key Components:**

| Component | Role | Implementation |
|-----------|------|----------------|
| `BenchmarkRunner` | Orchestrates benchmark execution for each sample | [src/stt_benchmark/pipeline/benchmark_runner.py]() |
| `SyntheticInput` | Plays audio files at real-time pace with VAD | Pipecat transport |
| `Silero VAD` | Detects speech start/stop events | Pipecat VAD processor |
| `STTService` | STT provider abstraction (20+ services) | [src/stt_benchmark/services.py]() |
| `MetricsCollector` | Captures timing data and computes TTFS | [src/stt_benchmark/pipeline/observers.py]() |
| `TranscriptionCollector` | Captures final transcription text | [src/stt_benchmark/pipeline/observers.py]() |

**Sources:** [README.md:222-241](), [src/stt_benchmark/cli/benchmark.py:132-179]()

### Pipeline Execution Flow

```mermaid
sequenceDiagram
    participant Runner as BenchmarkRunner
    participant Pipeline as PipelineTask
    participant Transport as SyntheticInput
    participant VAD as Silero VAD
    participant STT as STTService
    participant API as External API
    participant MetricsObs as MetricsCollector
    participant TransObs as TranscriptionCollector
    
    Runner->>Pipeline: create with observers
    Runner->>Transport: load audio file
    Runner->>Pipeline: run()
    
    loop Audio streaming
        Transport->>VAD: PCM audio frames
        Transport->>STT: PCM audio frames
        VAD->>VAD: detect speech
        STT->>API: stream audio
        API->>STT: partial transcripts
        STT->>TransObs: TranscriptionFrame (partial)
    end
    
    VAD->>VAD: silence detected (stop_secs)
    VAD->>MetricsObs: VADUserStoppedSpeakingFrame
    MetricsObs->>MetricsObs: record stop_timestamp
    MetricsObs->>MetricsObs: compute speech_end_time
    
    API->>STT: final transcript segment
    STT->>TransObs: TranscriptionFrame (final)
    TransObs->>TransObs: record final_transcript
    TransObs->>TransObs: record final_timestamp
    
    MetricsObs->>MetricsObs: TTFS = final_timestamp - speech_end_time
    
    Pipeline->>Runner: execution complete
    Runner->>Runner: collect results from observers
    Runner->>Runner: create BenchmarkResult
```

**Sources:** [src/stt_benchmark/pipeline/benchmark_runner.py](), [README.md:222-241]()

## The TTFS Calculation

### Timing Reference Points

The TTFS calculation uses two critical timestamps:

1. **`speech_end_time`**: When the user actually stopped speaking
2. **`final_transcript_time`**: When the last transcription segment was received

```
TTFS = final_transcript_time - speech_end_time
```

### Detailed Timing Diagram

```mermaid
graph LR
    subgraph "Timeline"
        T0["t=0<br/>VADUserStarted<br/>SpeakingFrame"]
        T1["t=T1<br/>Actual speech<br/>ends"]
        T2["t=T2<br/>VAD detects<br/>silence"]
        T3["t=T3<br/>Final transcript<br/>received"]
    end
    
    subgraph "Audio Flow"
        Audio["Audio streaming to STT provider"]
    end
    
    subgraph "Transcript Segments"
        Partial1["Partial transcript 1"]
        Partial2["Partial transcript 2"]
        Final["Final transcript"]
    end
    
    subgraph "VAD Events"
        StopFrame["VADUserStopped<br/>SpeakingFrame"]
    end
    
    subgraph "Calculated Values"
        SpeechEnd["speech_end_time<br/>= T2 - stop_secs"]
        TTFS["TTFS<br/>= T3 - speech_end_time"]
    end
    
    T0 -->|"User speaks"| T1
    T1 -->|"VAD delay"| T2
    T2 -->|"Processing"| T3
    
    T0 -.-> Audio
    Audio -.-> T3
    
    Audio -.-> Partial1
    Audio -.-> Partial2
    Audio -.-> Final
    
    T2 -.-> StopFrame
    StopFrame --> SpeechEnd
    T3 -.-> Final
    Final --> TTFS
    SpeechEnd --> TTFS
```

### The `speech_end_time` Calculation

The critical insight is that the VAD doesn't signal "user stopped speaking" immediately. It waits for a configured silence duration (`stop_secs`, default 0.2s) before emitting a `VADUserStoppedSpeakingFrame`.

Therefore:
```python
speech_end_time = vad_stop_timestamp - stop_secs
```

Where:
- `vad_stop_timestamp` is the timestamp of the `VADUserStoppedSpeakingFrame`
- `stop_secs` is the VAD silence threshold (default 0.2 seconds)

This adjustment ensures we measure from when the user **actually** stopped speaking, not when the VAD detected it.

**Sources:** [README.md:98-128](), [docs/measuring-ttfs.md:42-53]()

### Why the Final Transcript?

Streaming STT services emit multiple `TranscriptionFrame` objects as audio is processed:

```
TranscriptionFrame 1: "Hello how"
TranscriptionFrame 2: "Hello how are"
TranscriptionFrame 3: "Hello how are you"  ← Final
```

We cannot know when the STT service finalized audio for intermediate transcripts, so we measure from the **final** transcript segment. The VAD signal tells us when the user stopped speaking, allowing us to calculate meaningful latency even though transcription happens continuously.

### VAD `stop_secs` Parameter

The `--vad-stop-secs` CLI parameter configures the VAD silence threshold:

```bash
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.3
```

| Value | Effect |
|-------|--------|
| Lower (e.g., 0.1s) | VAD triggers faster, but may cut off slow speakers |
| Higher (e.g., 0.5s) | More conservative, but adds latency to measurement |
| Default (0.2s) | Balanced setting that works well in testing |

**Important:** The `stop_secs` value should match your production VAD configuration to get accurate TTFS measurements for your use case.

**Sources:** [src/stt_benchmark/cli/benchmark.py:55-60](), [docs/measuring-ttfs.md:66-72]()

## Implementation Details

### BenchmarkRunner Class

The `BenchmarkRunner` class orchestrates TTFS measurement for batches of audio samples:

```python
# Core responsibilities:
# 1. Load audio files
# 2. Create Pipecat pipeline with VAD and STT service
# 3. Attach observer instances
# 4. Execute pipeline and collect results
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `__init__(vad_stop_secs)` | Initialize with VAD configuration |
| `benchmark_batch()` | Run benchmarks for multiple samples |
| `_run_single_benchmark()` | Execute one sample measurement |
| `_create_pipeline()` | Build Pipecat pipeline with observers |

**Sources:** [src/stt_benchmark/pipeline/benchmark_runner.py]()

### Observer Pattern

The system uses Pipecat's observer pattern to capture data without modifying the core pipeline. Two observers run concurrently:

#### MetricsCollector Observer

Captures timing events and computes TTFS:

```python
# Pseudo-code representation of logic
class MetricsCollector:
    def on_vad_stopped_speaking(self, frame):
        # Record when VAD detected silence
        self.vad_stop_timestamp = frame.timestamp
        
        # Calculate when user actually stopped speaking
        self.speech_end_time = self.vad_stop_timestamp - vad_stop_secs
    
    def on_transcription_frame(self, frame):
        # Update final transcript timestamp on each segment
        self.final_transcript_time = frame.timestamp
    
    def compute_ttfs(self):
        # TTFS = time from speech end to final transcript
        return self.final_transcript_time - self.speech_end_time
```

#### TranscriptionCollector Observer

Captures the final transcription text:

```python
# Pseudo-code representation of logic
class TranscriptionCollector:
    def on_transcription_frame(self, frame):
        # Accumulate transcription segments
        self.transcription_text += frame.text
    
    def get_final_transcription(self):
        return self.transcription_text
```

**Sources:** [src/stt_benchmark/pipeline/observers.py](), [README.md:222-241]()

### Frame Flow Architecture

```mermaid
graph TB
    subgraph "Audio Input"
        AudioFile["Audio File<br/>16kHz PCM"]
    end
    
    subgraph "Frame Generation"
        SyntheticInput["SyntheticInput<br/>Transport"]
        AudioFrame["AudioRawFrame<br/>(PCM data)"]
    end
    
    subgraph "VAD Processing"
        VAD["Silero VAD"]
        VADStart["VADUserStarted<br/>SpeakingFrame"]
        VADStop["VADUserStopped<br/>SpeakingFrame"]
    end
    
    subgraph "STT Processing"
        STT["STTService"]
        TranscriptFrame["TranscriptionFrame<br/>(text, timestamp)"]
    end
    
    subgraph "Observation Layer"
        MetricsObs["MetricsCollector"]
        TransObs["TranscriptionCollector"]
    end
    
    subgraph "Results"
        TTFS["TTFS value"]
        Text["Transcription text"]
        Result["BenchmarkResult<br/>object"]
    end
    
    AudioFile --> SyntheticInput
    SyntheticInput --> AudioFrame
    
    AudioFrame --> VAD
    AudioFrame --> STT
    
    VAD --> VADStart
    VAD --> VADStop
    
    STT --> TranscriptFrame
    
    VADStop --> MetricsObs
    TranscriptFrame --> MetricsObs
    TranscriptFrame --> TransObs
    
    MetricsObs --> TTFS
    TransObs --> Text
    
    TTFS --> Result
    Text --> Result
```

**Sources:** [src/stt_benchmark/pipeline/benchmark_runner.py](), [src/stt_benchmark/pipeline/observers.py]()

## Storage and Statistical Analysis

### BenchmarkResult Data Model

Each benchmark run produces a `BenchmarkResult` object stored in the `benchmark_results` table:

| Field | Type | Description |
|-------|------|-------------|
| `sample_id` | str | Reference to audio sample |
| `service_name` | ServiceName | STT service that was tested |
| `model` | str (optional) | Service-specific model override |
| `ttfb_seconds` | float | TTFS value in seconds |
| `transcription` | str | Final transcription text |
| `error` | str (optional) | Error message if benchmark failed |
| `created_at` | datetime | Timestamp of benchmark execution |

**Sources:** [src/stt_benchmark/models.py](), [README.md:213-221]()

### Database Schema

```mermaid
erDiagram
    samples ||--o{ benchmark_results : "measured_for"
    
    samples {
        string sample_id PK
        string source_dataset
        string audio_path
        float duration_seconds
        datetime created_at
    }
    
    benchmark_results {
        string sample_id FK
        string service_name
        string model
        float ttfb_seconds
        string transcription
        string error
        datetime created_at
    }
```

**Sources:** [src/stt_benchmark/storage/database.py](), [README.md:213-221]()

### Statistics Computation

The `compute_statistics()` function aggregates TTFS measurements across all samples for a service:

**Computed Metrics:**

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| **Mean TTFS** | `sum(ttfs) / count(successful)` | Average latency |
| **Median TTFS** | `percentile(ttfs, 50)` | Typical user experience |
| **P95 TTFS** | `percentile(ttfs, 95)` | **Most important for production** |
| **P99 TTFS** | `percentile(ttfs, 99)` | Worst-case tail latency |
| **Success Rate** | `successful / total * 100%` | Reliability metric |

**Percentile Implementation:**

```python
# Pseudo-code showing percentile calculation
def compute_percentile(values: list[float], p: int) -> float:
    """Compute the p-th percentile of values."""
    sorted_values = sorted(values)
    index = (len(sorted_values) - 1) * (p / 100)
    
    # Linear interpolation between adjacent values
    lower = int(index)
    upper = lower + 1
    weight = index - lower
    
    if upper >= len(sorted_values):
        return sorted_values[lower]
    
    return sorted_values[lower] * (1 - weight) + sorted_values[upper] * weight
```

**Duration-Based Breakdown:**

Statistics are also computed by duration buckets to reveal patterns:

| Bucket | Range | Purpose |
|--------|-------|---------|
| `0-2s` | 0.0 - 2.0 seconds | Short utterances |
| `2-5s` | 2.0 - 5.0 seconds | Medium utterances |
| `5-10s` | 5.0 - 10.0 seconds | Long utterances |
| `10s+` | 10.0+ seconds | Very long utterances |

This breakdown can reveal if a service's latency scales with utterance length.

**Sources:** [src/stt_benchmark/analysis/statistics.py](), [README.md:36-50]()

### Batch Processing and Progress Tracking

The CLI provides real-time progress feedback during benchmark execution:

```python
# Progress tracking implementation (simplified)
with Progress() as progress:
    task = progress.add_task("Benchmarking deepgram...", total=num_samples)
    
    def callback(current, total, sample_id):
        progress.update(task, completed=current)
    
    results = await runner.benchmark_batch(
        samples,
        service_name,
        progress_callback=callback
    )
```

**Progress Display:**

```
Benchmarking deepgram... ━━━━━━━━━━━━━━━━━━━━━━━━ 87/100 0:02:15
```

**Sources:** [src/stt_benchmark/cli/benchmark.py:159-182]()

## Error Handling and Reliability

### Failure Modes

The system handles several failure scenarios gracefully:

| Failure Type | Handling | Storage |
|--------------|----------|---------|
| API timeout | Catch exception, store error message | `error` field populated |
| Invalid audio | Skip sample, log warning | No result stored |
| Network error | Retry with exponential backoff | Error recorded after retries |
| VAD failure | Use fallback timing | Warning logged |

### Skip Existing Results

The `--skip-existing` flag (default: `True`) prevents re-benchmarking:

```bash
# Only benchmark samples without existing results
uv run stt-benchmark run --services deepgram

# Force re-benchmark all samples
uv run stt-benchmark run --services deepgram --no-skip-existing
```

**Implementation:**

```python
# Logic for determining pending samples
if skip_existing:
    pending = await db.get_samples_without_results(service_name, model)
else:
    pending = all_samples
```

**Sources:** [src/stt_benchmark/cli/benchmark.py:50-54](), [src/stt_benchmark/cli/benchmark.py:140-155]()

## CLI Integration

### Running TTFS Benchmarks

```bash
# Benchmark a single service
uv run stt-benchmark run --services deepgram

# Benchmark multiple services
uv run stt-benchmark run --services deepgram,soniox,speechmatics

# Benchmark all configured services
uv run stt-benchmark run --services all

# Limit samples for testing
uv run stt-benchmark run --services deepgram --limit 50

# Adjust VAD threshold
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.3

# Use test database
uv run stt-benchmark run --services deepgram --test
```

### Output Format

```
STT Benchmark - Run Benchmarks

Services: deepgram
Sample limit: None
Skip existing: True
VAD stop secs: 0.2

Samples: 1000

Benchmarking deepgram...
  Pending samples: 1000
Benchmarking deepgram... ━━━━━━━━━━━━━━━━━━━━━━ 1000/1000 0:08:23
  Completed: 998
  Errors: 2
  Mean TTFB: 0.259s
  P95 TTFB:  0.298s

┏━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Service     ┃ TTFS Median  ┃ TTFS P95     ┃ Success    ┃
┡━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ deepgram    │ 247ms        │ 298ms        │ 99.8%      │
└─────────────┴──────────────┴──────────────┴────────────┘
```

**Sources:** [src/stt_benchmark/cli/benchmark.py:73-213](), [docs/measuring-ttfs.md:8-27]()

---

# Page: How TTFS is Measured

# How TTFS is Measured

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/measuring-ttfs.md](docs/measuring-ttfs.md)

</details>



This page provides a technical explanation of how Time To Final Segment (TTFS) latency is measured in the benchmark system, including the VAD-based speech end detection, timing calculation methodology, and implementation details using the pipecat-ai framework.

For interpreting TTFS results and understanding what the percentile metrics mean for production systems, see [Interpreting TTFS Metrics](#4.2). For using benchmark results to configure Pipecat voice agents, see [Pipecat Integration](#4.3). For a high-level conceptual overview of TTFS, see [Core Concepts](#1.2).

---

## The Challenge: Why STT TTFS is Different

Unlike LLM or TTS services where latency measurement is straightforward (discrete request in, response out), streaming STT services present a unique measurement challenge:

- **Continuous audio input**: Audio flows continuously to the STT service, not as discrete requests
- **Multiple transcript segments**: Services emit multiple `TranscriptionFrame` objects over time as they process audio
- **No clear request boundary**: There's no single "request sent" timestamp to measure from

The benchmark addresses this by measuring from when the user **actually stops speaking** (detected by VAD) to when the **final transcription segment** arrives. This represents the latency that directly impacts voice agent response times.

**Sources:** [README.md:98-127]()

---

## The Two Reference Points

TTFS calculation requires two precise timestamps:

### 1. Speech End Time

The moment when the user actually stopped speaking, calculated as:

```
speech_end_time = VADUserStoppedSpeakingFrame.timestamp - VAD.stop_secs
```

| Component | Description |
|-----------|-------------|
| `VADUserStoppedSpeakingFrame` | Frame emitted when VAD detects speech has stopped |
| `VAD.stop_secs` | Delay threshold before VAD triggers (default: 0.2 seconds) |

The subtraction of `stop_secs` accounts for the fact that VAD must wait for a period of silence before confirming speech has ended. By subtracting this delay, we get the approximate time when speech actually ceased.

### 2. Final Transcript Receipt Time

The timestamp when the last `TranscriptionFrame` is received from the STT service. For streaming STT:

- Services emit **multiple partial transcripts** as they process audio
- The **final transcript** is the last segment received after speech ends
- This represents when the STT service has finished processing the user's utterance

**TTFS Calculation:**
```
TTFS = final_transcript_receipt_time - speech_end_time
```

**Sources:** [README.md:122-126](), [docs/measuring-ttfs.md:42-52]()

---

## Measurement Timeline

#### Timeline: TTFS Measurement Reference Points

```mermaid
graph TB
    subgraph "Audio Stream and VAD Events"
        T0["t=0<br/>VADUserStartedSpeaking<br/>Speech begins"]
        ActualEnd["User stops<br/>speaking<br/>(actual moment)"]
        VADStop["VADUserStoppedSpeakingFrame<br/>emitted<br/>(speech_end + stop_secs)"]
    end
    
    subgraph "STT Processing"
        T1["TranscriptionFrame #1<br/>(partial)"]
        T2["TranscriptionFrame #2<br/>(partial)"]
        T3["TranscriptionFrame #N<br/>(final)"]
    end
    
    subgraph "Calculated Times"
        SpeechEndCalc["speech_end_time =<br/>VADStop.timestamp - stop_secs"]
        TTFSCalc["TTFS =<br/>T3.timestamp - speech_end_time"]
    end
    
    T0 -->|"Audio streaming"| ActualEnd
    ActualEnd -->|"stop_secs delay"| VADStop
    
    T0 -.->|"STT emits"| T1
    T1 -.->|"continues"| T2
    T2 -.->|"continues"| T3
    
    VADStop -->|"Subtract stop_secs"| SpeechEndCalc
    SpeechEndCalc -->|"Measure to final"| TTFSCalc
    T3 -->|"Final timestamp"| TTFSCalc
```

**Key observations:**

- **T1, T2**: Intermediate transcripts we cannot use for TTFS measurement (we don't know when STT finalized audio for these)
- **T3**: Final transcript segment, received after speech ends
- **Actual speech end**: Cannot be directly observed, estimated by `VADStop.timestamp - stop_secs`

**Sources:** [README.md:102-119]()

---

## Implementation Architecture

The benchmark implements TTFS measurement using the pipecat-ai framework's `PipelineTask` architecture with the observer pattern.

#### Component Architecture: TTFS Measurement Pipeline

```mermaid
graph TB
    subgraph "Pipeline Setup"
        AudioFile["16kHz PCM<br/>Audio File"]
        SyntheticInput["SyntheticInput<br/>Transport"]
        SileroVAD["Silero VAD<br/>(stop_secs=0.2)"]
    end
    
    subgraph "STT Service"
        STTService["STTService<br/>(via pipecat-ai)"]
    end
    
    subgraph "Observer Pattern"
        MetricsCollector["MetricsCollector<br/>observer"]
        TranscriptionCollector["TranscriptionCollector<br/>observer"]
    end
    
    subgraph "Frame Emissions"
        VADStart["VADUserStartedSpeaking<br/>Frame"]
        VADStop["VADUserStoppedSpeaking<br/>Frame"]
        TranscriptFrames["TranscriptionFrame(s)<br/>(multiple)"]
        MetricsFrame["MetricsFrame<br/>(contains TTFS)"]
    end
    
    subgraph "Storage"
        BenchmarkResults["benchmark_results<br/>table"]
    end
    
    AudioFile -->|"Loads"| SyntheticInput
    SyntheticInput -->|"Real-time playback"| STTService
    SyntheticInput -->|"Audio frames"| SileroVAD
    
    SileroVAD -->|"Emits"| VADStart
    SileroVAD -->|"Emits"| VADStop
    
    STTService -->|"Emits"| TranscriptFrames
    STTService -->|"Emits"| MetricsFrame
    
    VADStart -->|"Captures"| MetricsCollector
    VADStop -->|"Captures"| MetricsCollector
    TranscriptFrames -->|"Captures"| TranscriptionCollector
    MetricsFrame -->|"Captures"| MetricsCollector
    
    MetricsCollector -->|"Stores ttfb_seconds"| BenchmarkResults
    TranscriptionCollector -->|"Stores transcription"| BenchmarkResults
```

**Components:**

| Component | Role |
|-----------|------|
| `SyntheticInput` | Transport that plays audio files at real-time speed |
| Silero VAD | Voice activity detection with configurable `stop_secs` threshold |
| `STTService` | Pipecat abstraction over STT provider APIs (Deepgram, OpenAI, etc.) |
| `MetricsCollector` | Observer that captures VAD events and `MetricsFrame` for TTFS calculation |
| `TranscriptionCollector` | Observer that captures `TranscriptionFrame` objects for text storage |

**Sources:** [README.md:223-240](), Diagram 6 from system architecture

---

## Step-by-Step Measurement Process

### 1. Audio Playback Initialization

The benchmark loads a 16kHz PCM audio file and configures the pipeline:

```python
# Pseudocode representation of setup
synthetic_input = SyntheticInput(
    audio_file_path,
    vad_analyzer=SileroVADAnalyzer(
        stop_secs=0.2  # Configurable via --vad-stop-secs
    )
)

stt_service = create_stt_service(service_name)

pipeline = PipelineTask(
    transport=synthetic_input,
    processors=[stt_service],
    observers=[
        MetricsCollector(),
        TranscriptionCollector()
    ]
)
```

**Sources:** [README.md:162-164](), [docs/measuring-ttfs.md:67-72]()

### 2. VAD Event Capture

As audio plays, the Silero VAD emits frames:

- `VADUserStartedSpeakingFrame`: Marks speech onset (timestamp t=0 for this sample)
- `VADUserStoppedSpeakingFrame`: Emitted after `stop_secs` of silence

The `MetricsCollector` observer captures these events to calculate `speech_end_time`.

**Sources:** [README.md:104-110]()

### 3. Transcript Collection

The STT service processes the audio stream and emits multiple `TranscriptionFrame` objects:

- **Partial transcripts**: Intermediate segments as audio is processed
- **Final transcript**: Last segment after speech ends (identified as the final frame captured)

The `TranscriptionCollector` observer records all transcript text but only the **final** transcript timestamp is used for TTFS.

**Sources:** [README.md:125-127]()

### 4. TTFS Calculation

The STT service emits a `MetricsFrame` containing TTFS calculation:

```
ttfs_seconds = final_transcript_timestamp - (vad_stop_timestamp - stop_secs)
```

This value is captured by `MetricsCollector` and stored in the database as `ttfb_seconds` (Time To First Byte, the pipecat-ai naming convention).

**Sources:** [README.md:122-124]()

### 5. Database Storage

Results are persisted to the `benchmark_results` table:

| Column | Description |
|--------|-------------|
| `sample_id` | Foreign key to the audio sample |
| `service_name` | STT service identifier (e.g., "deepgram") |
| `ttfb_seconds` | The measured TTFS value |
| `transcription` | Final transcript text |
| `error` | NULL if successful, error message otherwise |

**Sources:** [README.md:213-220]()

---

## Code Implementation References

### Core Measurement Logic

The TTFS measurement is implemented through pipecat-ai's observer pattern. Key code locations:

| Component | Location | Purpose |
|-----------|----------|---------|
| Pipeline setup | [src/stt_benchmark/cli/run.py]() | Configures `SyntheticInput`, VAD, STT service, and observers |
| VAD configuration | [src/stt_benchmark/cli/run.py]() | Sets `stop_secs` parameter (default 0.2, customizable via `--vad-stop-secs`) |
| Metrics collection | Observer pattern in pipecat-ai | Captures `VADUserStoppedSpeakingFrame` and `MetricsFrame` |
| Database storage | [src/stt_benchmark/storage/database.py]() | Persists TTFS as `ttfb_seconds` in `benchmark_results` table |

### VAD Stop Threshold

The default `stop_secs=0.2` has been validated across extensive testing and is not recommended to change. However, it can be adjusted to match production configurations:

```bash
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.3
```

**Sources:** [docs/measuring-ttfs.md:66-72](), [README.md:162-164]()

---

## Database Schema for TTFS Storage

The `benchmark_results` table stores raw TTFS measurements per sample:

```sql
CREATE TABLE benchmark_results (
    id INTEGER PRIMARY KEY,
    sample_id INTEGER NOT NULL,
    service_name TEXT NOT NULL,
    ttfb_seconds REAL,           -- TTFS measurement
    transcription TEXT,
    error TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sample_id) REFERENCES samples(id)
);
```

**Aggregation for reporting:**

- Individual `ttfb_seconds` values are aggregated to compute median, P95, P99 percentiles
- Aggregation is performed by service name across all samples
- See [Interpreting TTFS Metrics](#4.2) for details on percentile calculations

**Sources:** [README.md:213-220]()

---

## Why the Final Transcript?

A common question: Why not measure from the first transcript segment?

**Answer:** For streaming STT services, we cannot determine when the service finalized audio processing for intermediate transcripts. The audio stream is continuous, and intermediate transcripts may represent:

- Partial processing of ongoing speech
- Speculative transcriptions that may be revised
- Incomplete utterances

Only the **final transcript** (received after speech has ended) represents the complete, finalized transcription of the user's utterance. This is what the downstream LLM will receive, making it the correct reference point for measuring perceived latency.

**Sources:** [README.md:126-127](), [docs/measuring-ttfs.md:44-51]()

---

## Summary

TTFS measurement in this benchmark:

1. **Uses VAD** to detect when speech actually ends (accounting for `stop_secs` delay)
2. **Captures the final transcript** as the reference point after speech ends
3. **Calculates TTFS** as `final_transcript_time - speech_end_time`
4. **Stores per-sample** measurements in `benchmark_results.ttfb_seconds`
5. **Aggregates across samples** to produce percentile metrics (median, P95, P99)

This methodology provides accurate measurement of the latency users actually experience—from when they stop speaking to when the voice agent has the complete transcript to begin processing.

**Sources:** [README.md:98-127](), [docs/measuring-ttfs.md:1-52]()

---

# Page: Interpreting TTFS Metrics

# Interpreting TTFS Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/measuring-ttfs.md](docs/measuring-ttfs.md)

</details>



This page explains how to interpret TTFS (Time To Final Segment) latency metrics from benchmark results and use them to make informed decisions about STT service selection and production configuration.

For details on how TTFS is measured, see [How TTFS is Measured](#4.1). For using these metrics in Pipecat voice agents, see [Pipecat Integration](#4.3).

---

## The Three Key TTFS Metrics

The benchmark system reports three latency metrics that capture different aspects of STT service performance:

| Metric | What It Measures | Typical Use Case |
|--------|------------------|------------------|
| **TTFS Median** | The middle value when all latencies are sorted | Describes typical user experience |
| **TTFS P95** | 95th percentile — only 5% of samples are slower | Production planning and SLA targets |
| **TTFS P99** | 99th percentile — only 1% of samples are slower | Pipecat `ttfs_p99_latency` configuration |

These metrics are calculated from per-sample TTFS values stored in the `benchmark_results` table's `ttfb_seconds` column. The aggregation logic computes percentiles across all successful transcriptions for each service.

**Sources:** [README.md:36-50](), [docs/measuring-ttfs.md:92-104]()

---

## Understanding Percentiles

### Percentile Diagram: Latency Distribution

```mermaid
graph LR
    subgraph "Distribution of 1000 TTFS Measurements"
        Samples["1000 samples<br/>sorted by latency"]
    end
    
    subgraph "Key Percentiles"
        P50["P50 (Median)<br/>500th sample<br/>Typical latency"]
        P95["P95<br/>950th sample<br/>95% are faster"]
        P99["P99<br/>990th sample<br/>99% are faster"]
    end
    
    subgraph "What They Tell You"
        Median_Use["Median: Average experience<br/>Most users see this"]
        P95_Use["P95: Worst-case regular<br/>1 in 20 interactions"]
        P99_Use["P99: Extreme outliers<br/>1 in 100 interactions"]
    end
    
    Samples --> P50
    Samples --> P95
    Samples --> P99
    
    P50 --> Median_Use
    P95 --> P95_Use
    P99 --> P99_Use
```

**Sources:** [docs/measuring-ttfs.md:92-104]()

### Why Not Just Use Average?

Average (mean) latency can be misleading because a few very slow samples can skew the result upward. Percentiles are more robust:

- **Median (P50)**: Unaffected by extreme outliers. Half of samples are faster, half are slower.
- **P95**: Captures the "worst-case regular" performance. This is what your users will experience when things aren't going perfectly.
- **P99**: Extreme outliers. Important for timeout configuration but less representative of typical experience.

### Example: Why Percentiles Matter

Consider two services with the same median (250ms) but different P95 values:

| Service | Median | P95 | P99 | Assessment |
|---------|--------|-----|-----|------------|
| Service A | 250ms | 280ms | 320ms | **Consistent** — tight latency distribution |
| Service B | 250ms | 850ms | 1500ms | **Inconsistent** — frequent high-latency spikes |

Service B would feel unreliable in production despite having the same typical latency. The P95 reveals the inconsistency.

**Sources:** [README.md:34-35]()

---

## Why P95 Matters Most for Voice Agents

### Conversational Flow Impact

```mermaid
graph TB
    subgraph "User Interaction Timeline"
        UserSpeaks["User speaks<br/>3-5 seconds"]
        UserStops["User stops"]
        WaitForSTT["Waiting for STT<br/>TTFS delay"]
        LLMProcessing["LLM processing<br/>~500-1000ms"]
        AgentResponds["Agent responds"]
    end
    
    subgraph "Impact of Different P95 Values"
        Low["P95 = 300ms<br/>Total delay: ~800-1300ms<br/>✓ Feels conversational"]
        
        Medium["P95 = 600ms<br/>Total delay: ~1100-1600ms<br/>⚠ Noticeable pause"]
        
        High["P95 = 1200ms<br/>Total delay: ~1700-2200ms<br/>✗ Breaks conversational flow"]
    end
    
    UserSpeaks --> UserStops
    UserStops --> WaitForSTT
    WaitForSTT --> LLMProcessing
    LLMProcessing --> AgentResponds
    
    WaitForSTT -.->|"Determines total latency"| Low
    WaitForSTT -.->|"Determines total latency"| Medium
    WaitForSTT -.->|"Determines total latency"| High
```

**Sources:** [README.md:34-35]()

### The 5% Rule

P95 represents what happens in **1 out of every 20 interactions**. In a typical voice agent session with 50-100 turns:
- Users will experience P95 latency **2-5 times per conversation**
- If P95 is poor, these delays will be noticeable and frustrating
- Median latency only tells you what happens when everything goes well

This is why the benchmark results highlight P95 latency as the most important metric for production voice agents.

**Sources:** [README.md:34-35]()

---

## Quality Thresholds and Assessment Guidelines

### TTFS Quality Tiers

| TTFS Range | Quality | Suitability | User Experience |
|------------|---------|-------------|-----------------|
| **< 300ms** | Excellent | Real-time voice agents | Feels immediate, natural conversation |
| **300-500ms** | Good | Most interactive applications | Acceptable, slight pause |
| **500-800ms** | Fair | Batch or less interactive use | Noticeable latency |
| **> 800ms** | Poor | Non-interactive only | Breaks conversational flow |

**Important:** Apply these thresholds to **P95**, not median. A service with median 250ms and P95 900ms is in the "Poor" category for production use.

**Sources:** [docs/analysis.md:240-257]()

### Example Service Comparison

From the benchmark results table in [README.md:9-20]():

| Service | TTFS Median | TTFS P95 | Assessment |
|---------|-------------|----------|------------|
| deepgram | 247ms | 298ms | ✓ Excellent — both metrics under 300ms |
| soniox | 249ms | 281ms | ✓ Excellent — consistently fast |
| assemblyai | 256ms | 362ms | ✓ Good — P95 slightly above 300ms but acceptable |
| google | 878ms | 1155ms | ✗ Poor — high latency unsuitable for real-time |

**Sources:** [README.md:9-20]()

---

## Metrics Calculation and Storage

### Database to Statistics Pipeline

```mermaid
graph TB
    subgraph "Per-Sample Storage"
        BenchmarkResults["benchmark_results table<br/>Columns:<br/>• sample_id<br/>• service_name<br/>• ttfb_seconds<br/>• transcription<br/>• error"]
    end
    
    subgraph "Aggregation Query"
        FilterSuccess["Filter: error IS NULL"]
        GroupByService["Group by service_name"]
        CalculatePercentiles["Calculate percentiles:<br/>• PERCENTILE_CONT(0.5)<br/>• PERCENTILE_CONT(0.95)<br/>• PERCENTILE_CONT(0.99)"]
    end
    
    subgraph "Report Output"
        TTFSMedian["TTFS Median<br/>displayed in report"]
        TTFSP95["TTFS P95<br/>⭐ highlighted metric"]
        TTFSP99["TTFS P99<br/>for Pipecat config"]
    end
    
    BenchmarkResults --> FilterSuccess
    FilterSuccess --> GroupByService
    GroupByService --> CalculatePercentiles
    
    CalculatePercentiles --> TTFSMedian
    CalculatePercentiles --> TTFSP95
    CalculatePercentiles --> TTFSP99
```

The statistics engine in the analysis code computes these values from the raw `ttfb_seconds` measurements. Each sample's TTFS is stored individually, allowing re-calculation of percentiles as more data is collected.

**Sources:** [README.md:214-220](), High-Level Diagram 6

---

## Comparing Services Using TTFS Metrics

### Decision Framework

```mermaid
graph TD
    Start["Need to select STT service"]
    
    CheckUseCase{"Use case?"}
    
    RealTime["Real-time voice agent"]
    Batch["Batch transcription"]
    
    CheckP95{"P95 < 300ms?"}
    CheckP95Acceptable{"P95 < 500ms?"}
    
    Excellent["✓ Excellent choice<br/>Use this service"]
    Acceptable["⚠ Acceptable<br/>May have occasional delays"]
    CheckAccuracy{"Need high accuracy?"}
    UseAnyway["✓ OK for batch use<br/>Latency not critical"]
    FindAlternative["✗ Find faster service<br/>or accept trade-off"]
    
    Start --> CheckUseCase
    
    CheckUseCase -->|"Interactive"| RealTime
    CheckUseCase -->|"Non-interactive"| Batch
    
    RealTime --> CheckP95
    CheckP95 -->|"Yes"| Excellent
    CheckP95 -->|"No"| CheckP95Acceptable
    CheckP95Acceptable -->|"Yes"| Acceptable
    CheckP95Acceptable -->|"No"| CheckAccuracy
    CheckAccuracy -->|"Yes"| FindAlternative
    CheckAccuracy -->|"No"| FindAlternative
    
    Batch --> UseAnyway
```

**Sources:** [docs/analysis.md:240-257]()

### Latency vs Accuracy Trade-offs

The benchmark results reveal that services fall into three categories:

**Fast + Accurate (Pareto Optimal)**
- Services on the Pareto frontier
- Example: Deepgram (P95: 298ms, WER: 1.71%)
- Example: Soniox (P95: 281ms, WER: 1.25%)

**Fast + Less Accurate**
- Low latency but higher error rates
- Example: Cartesia (P95: 364ms, WER: 3.92%)
- Trade-off: Speed for accuracy

**Slow + Accurate**
- High accuracy but higher latency
- Example: Azure (P95: 1345ms, WER: 1.21%)
- Trade-off: Accuracy for speed

The Pareto frontier visualization in the main README shows which services are optimal — no other service beats them on both metrics simultaneously.

**Sources:** [README.md:22-35]()

---

## From Benchmarks to Production Configuration

### Using P99 in Pipecat

The `report` command outputs TTFS P99 values specifically for configuring Pipecat's `ttfs_p99_latency` parameter. This tells the context aggregator how long to wait before concluding that the final transcript has arrived.

**Benchmark Output:**
```
| Service    | TTFS P99 |
|------------|----------|
| deepgram   | 326ms    |
```

**Pipecat Configuration:**
```python
from pipecat.services.deepgram import DeepgramSTTService

stt = DeepgramSTTService(
    api_key=os.getenv("DEEPGRAM_API_KEY"),
    ttfs_p99_latency=0.326,  # Use P99 value from benchmark
)
```

This ensures that in 99% of cases, your agent waits long enough for the complete transcription before proceeding to LLM inference.

**Sources:** [docs/measuring-ttfs.md:31-40](), [README.md:52-54]()

### Why P99 for Configuration?

Using P99 instead of P95 provides extra margin:
- **99% coverage**: Only 1 in 100 interactions will time out prematurely
- **Safety margin**: Accounts for network variance and service fluctuations
- **Better UX**: Reduces incomplete transcripts reaching the LLM

However, you can adjust this based on your application:
- **Use P95** if you want faster responses and can tolerate occasional incomplete transcripts
- **Use P99** (recommended) for most production applications
- **Use P99 + buffer** for critical applications where accuracy is paramount

**Sources:** [docs/measuring-ttfs.md:92-104]()

---

## Statistical Significance

### Sample Size Recommendations

| Sample Count | P50 Stability | P95 Stability | P99 Stability |
|--------------|---------------|---------------|---------------|
| 10 samples | Rough estimate | Unreliable | Very unreliable |
| 50 samples | Good estimate | Fair estimate | Rough estimate |
| 100 samples | Stable | Good estimate | Fair estimate |
| 500+ samples | Very stable | Stable | Good estimate |

**Recommendation:** Use at least 100 samples for P95 measurements used in production decisions. Use 500+ samples if you need reliable P99 values.

The `download` command defaults to fetching enough samples for statistically meaningful percentiles:

```bash
# Minimum for reliable P95
uv run stt-benchmark download --num-samples 100

# Recommended for production decisions
uv run stt-benchmark download --num-samples 500
```

**Sources:** [docs/measuring-ttfs.md:56-64]()

---

## Interpreting Report Output

### Service Comparison Table

When you run `uv run stt-benchmark report`, the output table shows all three metrics:

```
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┓
┃ Service    ┃ TTFS Median ┃ TTFS P95 ┃ TTFS P99 ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━┩
│ deepgram   │       257ms │    309ms │    386ms │
│ google     │       878ms │   1155ms │   1570ms │
└────────────┴─────────────┴──────────┴──────────┘
```

**How to read this:**
- **Median** tells you the typical experience (what users get most of the time)
- **P95** tells you the worst-case regular performance (what to expect when things aren't perfect)
- **P99** tells you extreme outliers (use for timeout configuration)

**Look for:**
- Services where P95 is close to median (consistent performance)
- Services where P95 is far from median (high variance, unpredictable)
- Services meeting your P95 threshold for the use case

**Sources:** [docs/analysis.md:159-174]()

### Detailed Service Report

The `--service` flag generates detailed analysis including latency distribution by audio duration:

```bash
uv run stt-benchmark report --service deepgram
```

This creates `validation_summary.txt` with TTFS percentiles broken down by sample duration buckets, helping identify if certain audio lengths cause higher latency.

**Sources:** [docs/analysis.md:177-198]()

---

## Common Misinterpretations

### Mistake: Focusing Only on Median

**Wrong:** "Service A has median 250ms, so it's fast enough."

**Right:** "Service A has median 250ms and P95 850ms. While typical latency is good, 1 in 20 interactions will have unacceptable delays."

### Mistake: Comparing Across Different Networks

TTFS measurements include network latency from your benchmark location to the STT service. Results may differ in production if your server location differs from your benchmark environment.

**Solution:** Run benchmarks from your production network location for accurate measurements.

### Mistake: Ignoring Sample Count

**Wrong:** "I tested 10 samples and got P95 of 300ms."

**Right:** "With only 10 samples, P95 (the 9.5th sample) is not statistically meaningful. I need at least 100 samples for reliable P95."

**Sources:** [docs/measuring-ttfs.md:56-64]()

---

## Next Steps

- [Pipecat Integration](#4.3): Configure your voice agent using these benchmark results
- [Understanding Reports](#7.1): Learn to interpret all report sections in detail
- [Statistical Analysis](#7.2): Deep dive into WER and TTFS statistics

---

# Page: Pipecat Integration

# Pipecat Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/measuring-ttfs.md](docs/measuring-ttfs.md)

</details>



This page explains how to use TTFS benchmark results to configure `ttfs_p99_latency` in Pipecat voice agents. This parameter helps Pipecat's context aggregator make better decisions about when to proceed to LLM inference versus waiting for additional transcript segments.

For information about how TTFS is measured, see [How TTFS is Measured](#4.1). For guidance on interpreting the raw latency metrics, see [Interpreting TTFS Metrics](#4.2).

## What is ttfs_p99_latency?

The `ttfs_p99_latency` parameter was introduced in Pipecat 0.0.102 to inform the context aggregator about STT service latency characteristics. This parameter represents the 99th percentile TTFS latency for your specific STT service configuration, measured in seconds.

When configured, Pipecat uses this value to determine how long to wait for final transcription segments before proceeding with downstream processing. Without this configuration, the context aggregator uses conservative default timeouts that may be either too long (causing unnecessary latency) or too short (missing final segments).

**Key behavior impacts:**

| Without ttfs_p99_latency | With ttfs_p99_latency |
|-------------------------|----------------------|
| Uses conservative default timeout | Uses measured P99 latency specific to your service |
| May wait too long, adding unnecessary latency | Optimizes wait time based on real measurements |
| May timeout too early, missing final segments | Accounts for 99% of actual latency distribution |
| Same timeout for all services | Service-specific configuration |

Sources: [docs/measuring-ttfs.md:31-40]()

## Workflow: From Benchmark to Configuration

```mermaid
graph TB
    subgraph "Step 1: Run Benchmark"
        Download["stt-benchmark download<br/>--num-samples 100"]
        Run["stt-benchmark run<br/>--services deepgram"]
        Download --> Run
    end
    
    subgraph "Step 2: Extract Results"
        Report["stt-benchmark report"]
        Run --> Report
        
        ReportOutput["TTFS Median: 247ms<br/>TTFS P95: 298ms<br/>TTFS P99: 326ms"]
        Report --> ReportOutput
    end
    
    subgraph "Step 3: Configure Pipecat"
        P99Value["Extract P99 value:<br/>326ms = 0.326 seconds"]
        ReportOutput --> P99Value
        
        PipecatCode["DeepgramSTTService(<br/>  api_key=...,<br/>  ttfs_p99_latency=0.326<br/>)"]
        P99Value --> PipecatCode
    end
    
    subgraph "Step 4: Runtime Behavior"
        ContextAgg["Context Aggregator"]
        PipecatCode --> ContextAgg
        
        Decision["Wait up to 326ms after<br/>speech end for final segment"]
        ContextAgg --> Decision
        
        LLMInference["Proceed to LLM with<br/>complete transcript"]
        Decision --> LLMInference
    end
    
    style ReportOutput fill:#f0f0f0
    style P99Value fill:#f0f0f0
```

**Workflow: From TTFS Benchmark Results to Pipecat Configuration**

This diagram shows the complete workflow from running benchmarks to configuring production voice agents. The P99 value from the benchmark report is converted to seconds and used as the `ttfs_p99_latency` parameter.

Sources: [docs/measuring-ttfs.md:8-29](), [README.md:52-54]()

## Extracting P99 Values from Reports

The `report` command displays TTFS percentiles in milliseconds. Convert the P99 value to seconds for use in Pipecat:

**Example report output:**
```
| Service    | TTFS Median | TTFS P95 | TTFS P99 |
|------------|-------------|----------|----------|
| deepgram   | 247ms       | 298ms    | 326ms    |
```

**Conversion to Pipecat configuration:**
- P99 value: `326ms`
- Convert to seconds: `326 / 1000 = 0.326`
- Use in Pipecat: `ttfs_p99_latency=0.326`

The conversion formula is straightforward: divide milliseconds by 1000 to get seconds. Always use the **P99** value, not median or P95, to ensure the timeout accommodates 99% of actual latency.

Sources: [README.md:44-46](), [docs/measuring-ttfs.md:93-103]()

## Pipecat Service Configuration

```mermaid
graph LR
    subgraph "Benchmark Results Database"
        ResultsDB[("results.db")]
        BenchmarkTable["benchmark_results table"]
        ResultsDB --> BenchmarkTable
        
        TTFSMetrics["Per-sample TTFS values:<br/>sample_id, service_name,<br/>ttfb_seconds"]
        BenchmarkTable --> TTFSMetrics
    end
    
    subgraph "Statistical Aggregation"
        Stats["Statistics Engine"]
        TTFSMetrics --> Stats
        
        Percentiles["Calculate percentiles:<br/>Median, P95, P99"]
        Stats --> Percentiles
    end
    
    subgraph "Report Output"
        ReportCmd["stt-benchmark report"]
        Percentiles --> ReportCmd
        
        ServiceMetrics["deepgram: P99=0.326s<br/>soniox: P99=0.310s<br/>openai: P99=1.655s"]
        ReportCmd --> ServiceMetrics
    end
    
    subgraph "Pipecat Configuration"
        DeepgramSvc["DeepgramSTTService(<br/>  ttfs_p99_latency=0.326<br/>)"]
        
        SonioxSvc["SonioxSTTService(<br/>  ttfs_p99_latency=0.310<br/>)"]
        
        OpenAISvc["OpenAISTTService(<br/>  ttfs_p99_latency=1.655<br/>)"]
        
        ServiceMetrics --> DeepgramSvc
        ServiceMetrics --> SonioxSvc
        ServiceMetrics --> OpenAISvc
    end
    
    style ServiceMetrics fill:#f0f0f0
```

**Service-Specific Configuration Mapping**

Each STT service has different latency characteristics. This diagram shows how P99 values from the benchmark are mapped to service-specific configurations in Pipecat. Note the significant variation: Deepgram at 326ms versus OpenAI at 1655ms.

### Configuration Example

Here is the canonical pattern for configuring `ttfs_p99_latency` in Pipecat STT services:

```python
from pipecat.services.deepgram import DeepgramSTTService
import os

stt = DeepgramSTTService(
    api_key=os.getenv("DEEPGRAM_API_KEY"),
    ttfs_p99_latency=0.326,  # From benchmark P99: 326ms
)
```

The same pattern applies to all Pipecat STT services that support the `ttfs_p99_latency` parameter (available in Pipecat 0.0.102+).

Sources: [docs/measuring-ttfs.md:31-40](), [README.md:9-20]()

## Service-Specific Latency Characteristics

Different STT services exhibit vastly different latency profiles. Use the benchmark to measure your specific service and configuration:

| Service Category | Example Services | Typical P99 Range | Configuration Impact |
|-----------------|------------------|-------------------|---------------------|
| **Low-latency streaming** | Deepgram, Soniox, AssemblyAI | 250-450ms | Enables faster agent responses |
| **Cloud-optimized** | Azure, Google, AWS | 1000-2000ms | Requires longer wait times |
| **API-based** | OpenAI, ElevenLabs | 400-1700ms | Highly variable, measure carefully |

These ranges are from the benchmark results in [README.md:9-20](). Your actual latency may differ based on:

- Network location relative to service endpoints
- Service tier or plan
- Time of day and service load
- Specific model or configuration options
- Audio characteristics (sample rate, encoding)

**Always run your own benchmarks** with your production configuration and network environment. The published results provide guidance but may not reflect your specific deployment.

Sources: [README.md:9-20](), [docs/measuring-ttfs.md:56-73]()

## Impact on Voice Agent Behavior

The `ttfs_p99_latency` parameter directly affects conversational responsiveness in Pipecat voice agents:

```mermaid
stateDiagram-v2
    [*] --> UserSpeaking: "User starts speaking"
    UserSpeaking --> VADDetectsStop: "User stops speaking"
    
    state "Context Aggregator Decision Point" as Decision {
        VADDetectsStop --> WaitingForFinal: "Start P99 timeout"
        
        state "Two possible paths" as Paths {
            WaitingForFinal --> FinalArrives: "Final transcript arrives<br/>(within P99 window)"
            WaitingForFinal --> TimeoutExpires: "P99 timeout expires<br/>(no final transcript)"
        }
        
        FinalArrives --> ProceedToLLM: "Use complete transcript"
        TimeoutExpires --> ProceedToLLM: "Use last known transcript"
    }
    
    ProceedToLLM --> LLMInference: "Process with LLM"
    LLMInference --> TTSResponse: "Generate response"
    TTSResponse --> [*]: "Agent speaks"
    
    note right of WaitingForFinal
        ttfs_p99_latency determines
        how long to wait here
    end note
    
    note right of ProceedToLLM
        99% of the time, final
        transcript arrives in time
    end note
```

**Voice Agent State Machine with TTFS Configuration**

This state diagram shows how `ttfs_p99_latency` controls the context aggregator's waiting behavior. In 99% of cases, the final transcript arrives within the configured window, enabling the agent to respond with complete information.

### Behavioral Trade-offs

| Configuration | Benefit | Risk |
|---------------|---------|------|
| **P99 value (recommended)** | Captures 99% of final transcripts<br/>Minimal added latency | 1% of interactions may timeout |
| **P95 value (too aggressive)** | Faster response time | 5% of interactions miss final segments |
| **P99 + buffer (conservative)** | Nearly 100% capture rate | Adds unnecessary latency to 99% of interactions |
| **No configuration (default)** | Simple setup | Unpredictable behavior, may be too fast or too slow |

The P99 value strikes the optimal balance for most production deployments: it accommodates the vast majority of actual latency while minimizing unnecessary waiting.

Sources: [docs/measuring-ttfs.md:31-40](), [README.md:34]()

## Best Practices

### Minimum Sample Size

Use at least 100 samples when benchmarking for production configuration:

```bash
uv run stt-benchmark download --num-samples 100
uv run stt-benchmark run --services deepgram
```

Percentile estimates become more stable with larger sample sizes. For P99 specifically, 100 samples provides reasonably stable estimates. With fewer samples, P99 can be noisy.

### VAD Configuration Consistency

Match the VAD `stop_secs` configuration between benchmarking and production:

**If your Pipecat production code uses:**
```python
transport = DailyTransport(
    # ... other config ...
    vad_stop_secs=0.3,  # Custom VAD threshold
)
```

**Then benchmark with the same value:**
```bash
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.3
```

The default `stop_secs` is `0.2`, which works well in testing and is recommended unless you have specific requirements. Inconsistent VAD configuration between benchmark and production invalidates the measurements.

Sources: [docs/measuring-ttfs.md:66-72](), [README.md:162-164]()

### Service-Specific Measurements

Different services have different latency profiles. Always measure each service individually:

```bash
# Measure each service you're considering
uv run stt-benchmark run --services deepgram,soniox,openai

# Get service-specific P99 values
uv run stt-benchmark report
```

Do not reuse P99 values across different services, even from the same provider (e.g., `deepgram` vs `deepgram_flux` have different latency characteristics).

### Re-benchmark After Changes

Re-run benchmarks when any of these factors change:

- STT service provider or model
- Pipecat version (especially major updates)
- Network deployment location
- Service tier or plan changes
- VAD configuration (`stop_secs`)
- Audio processing pipeline modifications

The `ttfs_p99_latency` value is tied to your specific configuration and deployment environment. Changes to any component may affect latency distribution.

Sources: [docs/measuring-ttfs.md:56-89]()

## Verification and Monitoring

After deploying with `ttfs_p99_latency` configured, monitor actual production latency to verify the configuration remains accurate:

**Signs your P99 value may be outdated:**
- Frequent incomplete transcriptions in production
- User reports of agent interrupting or responding to partial speech
- Production logs showing consistent STT timeouts
- Observed latency degradation from the service provider

**Recommended approach:**
1. Run initial benchmark to establish baseline P99
2. Configure Pipecat with measured value
3. Monitor production transcription completeness
4. Re-benchmark quarterly or after significant changes
5. Update `ttfs_p99_latency` if P99 shifts significantly (>20%)

The benchmark provides a point-in-time measurement. Service latency can change due to provider updates, network conditions, or traffic patterns.

Sources: [docs/measuring-ttfs.md:1-108](), [README.md:52-54]()

---

# Page: Semantic WER Evaluation

# Semantic WER Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



## Purpose and Scope

This page explains how the STT Benchmark system evaluates transcription accuracy using **Semantic WER** (Word Error Rate), a novel approach that measures only errors that would impact downstream LLM applications. Unlike traditional WER, which treats all word differences equally, Semantic WER uses Claude to determine whether differences actually change meaning.

This page covers the evaluation methodology, normalization process, Claude-based comparison, and result storage. For details on specific aspects:
- For understanding what counts as an error, see [What Semantic WER Measures](#5.1)
- For the Claude prompt and reasoning process, see [Claude-Based Evaluation](#5.2)
- For interpreting WER percentages, see [WER Quality Tiers](#5.3)

**Sources:** [README.md:129-144](), [docs/cli.md:319-366]()

---

## Why Semantic WER

Traditional WER calculates errors by counting character-level edit distance between reference and hypothesis text. This approach has fundamental problems for evaluating STT quality in conversational AI:

| Traditional WER Problem | Example | Semantic WER Solution |
|------------------------|---------|----------------------|
| Contractions count as multiple errors | "don't" vs "do not" = 2 errors | Ignored - semantically identical |
| Punctuation differences penalized | "Hello." vs "Hello" = 1 error | Ignored - no meaning change |
| Equivalent phrasings treated as wrong | "gonna" vs "going to" = 2 errors | Ignored - equivalent meaning |
| Singular/plural treated equally to hallucinations | "license" vs "licenses" = same as nonsense | Weighted by semantic impact |

For voice agents using LLMs, what matters is whether the transcription preserves enough meaning for the LLM to understand user intent. Semantic WER measures this directly by asking Claude: "Would this difference confuse an LLM agent?"

**Sources:** [README.md:129-144]()

---

## Semantic WER Evaluation Pipeline

```mermaid
graph TB
    subgraph Input["Input Data"]
        GT["Ground Truth<br/>(ground_truths table)"]
        HYP["STT Transcription<br/>(benchmark_results.transcription)"]
    end
    
    subgraph Normalization["Normalization Layer"]
        NormRef["normalize_text()<br/>Reference normalization"]
        NormHyp["normalize_text()<br/>Hypothesis normalization"]
        
        NormOut["Normalized texts stored<br/>for auditability"]
    end
    
    subgraph Claude["Claude 3.5 Sonnet Evaluation"]
        Prompt["Semantic comparison prompt<br/>with evaluation rules"]
        Analysis["Claude determines:<br/>- Meaningful differences<br/>- Error classification<br/>- Reasoning trace"]
    end
    
    subgraph Calculation["WER Calculation"]
        Errors["Count errors:<br/>- Substitutions<br/>- Deletions<br/>- Insertions"]
        Formula["WER = total_errors / reference_words"]
    end
    
    subgraph Storage["Result Storage"]
        Metrics["wer_metrics table:<br/>- sample_id<br/>- service_name<br/>- wer (percentage)<br/>- error counts<br/>- reference_words"]
        
        Traces["semantic_wer_traces table:<br/>- Claude reasoning<br/>- Normalized texts<br/>- Timestamp"]
    end
    
    GT --> NormRef
    HYP --> NormHyp
    
    NormRef --> NormOut
    NormHyp --> NormOut
    
    NormOut --> Prompt
    Prompt --> Analysis
    
    Analysis --> Errors
    Errors --> Formula
    
    Formula --> Metrics
    Analysis --> Traces
    
    style Metrics fill:#f9f9f9
    style Traces fill:#f9f9f9
```

**Semantic WER Evaluation Pipeline**

The evaluation process consists of four stages:

1. **Normalization**: Both ground truth and hypothesis text are normalized using consistent rules
2. **Claude Evaluation**: Normalized texts are sent to Claude with a semantic comparison prompt
3. **Error Classification**: Claude identifies substitutions, deletions, and insertions that matter semantically
4. **Storage**: WER percentage and full reasoning traces are persisted to the database

**Sources:** [README.md:129-144](), [docs/cli.md:352-366]()

---

## Text Normalization

Before semantic comparison, both reference (ground truth) and hypothesis (STT output) texts are normalized to ensure Claude focuses on meaningful differences. The normalization process standardizes formatting while preserving semantic content.

### Normalization Rules

```mermaid
graph LR
    Raw["Raw Text"]
    
    subgraph normalize["normalize_text() function"]
        Lower["Lowercase conversion"]
        Strip["Whitespace trimming"]
        Punct["Punctuation removal"]
        Contract["Contraction expansion"]
        Clean["Cleanup artifacts"]
    end
    
    Normalized["Normalized Text"]
    
    Raw --> Lower
    Lower --> Strip
    Strip --> Punct
    Punct --> Contract
    Contract --> Clean
    Clean --> Normalized
    
    style Normalized fill:#f9f9f9
```

**Text Normalization Pipeline**

The normalized versions are **stored in the database** alongside the original text for full auditability. This allows:
- Debugging WER calculations by inspecting exactly what Claude compared
- Re-running evaluations with different normalization rules without re-transcribing
- Provider verification by sharing the normalized texts used in calculations

**Sources:** [docs/cli.md:473-488](), [README.md:129-144]()

---

## Claude-Based Semantic Comparison

The heart of Semantic WER is the Claude 3.5 Sonnet evaluation. Claude receives the normalized reference and hypothesis texts along with a carefully designed prompt that defines semantic equivalence rules.

### Evaluation Flow

```mermaid
graph TB
    subgraph Inputs["Input to Claude"]
        NormRef["Normalized Reference:<br/>'hello i need to book a flight'"]
        NormHyp["Normalized Hypothesis:<br/>'hello i need to book a flight'"]
        Rules["Evaluation Rules:<br/>- Ignore contractions<br/>- Ignore filler words<br/>- Count semantic changes<br/>- Count hallucinations"]
    end
    
    subgraph Claude["Claude 3.5 Sonnet"]
        Reasoning["Step-by-step analysis:<br/>1. Identify differences<br/>2. Classify each difference<br/>3. Determine semantic impact"]
        
        Classification["Error Classification:<br/>- substitutions: 2<br/>- deletions: 1<br/>- insertions: 0<br/>- reasoning: '...'"]
    end
    
    subgraph Outputs["Outputs"]
        Metrics["WER Metrics:<br/>- total_errors = 3<br/>- reference_words = 7<br/>- wer = 42.86%"]
        
        Trace["Semantic Trace:<br/>- Full reasoning<br/>- Normalized texts<br/>- Error breakdown"]
    end
    
    NormRef --> Reasoning
    NormHyp --> Reasoning
    Rules --> Reasoning
    
    Reasoning --> Classification
    
    Classification --> Metrics
    Classification --> Trace
    
    style Claude fill:#f9f9f9
```

**Claude Semantic Comparison Flow**

### What Claude Ignores

These differences are **not counted as errors** because they don't impact LLM understanding:

| Category | Examples |
|----------|----------|
| **Punctuation** | "Hello." vs "Hello" |
| **Capitalization** | "hello" vs "Hello" |
| **Contractions** | "don't" → "do not", "I'm" → "I am" |
| **Filler words** | "um", "uh", "like", "you know" |
| **Number formats** | "3" → "three", "twenty" → "20" |
| **Singular/plural** | "license" → "licenses" (context-dependent) |
| **Equivalent phrasings** | "gonna" → "going to", "wanna" → "want to" |

### What Claude Counts

These differences **are counted as errors** because they change meaning:

| Category | Examples |
|----------|----------|
| **Semantic substitutions** | "book" → "cook" (changes verb meaning) |
| **Hallucinations** | Adding words that weren't spoken |
| **Missing critical words** | Dropping nouns, verbs that change intent |
| **Wrong names** | "John" → "Jane" |
| **Wrong numbers** | "three" → "five" (not format, actual value) |
| **Negations** | Missing or adding "not" |
| **Factual errors** | "Monday" → "Tuesday" |

**Sources:** [README.md:135-141](), [docs/cli.md:354-366]()

---

## Error Classification and WER Formula

Claude's evaluation produces three error counts that feed into the WER calculation:

### Error Types

```mermaid
graph LR
    subgraph Reference["Reference (Ground Truth)"]
        R1["'I need to book a flight'"]
    end
    
    subgraph Hypothesis["Hypothesis (STT Output)"]
        H1["'I need to cook the flight'"]
    end
    
    subgraph Errors["Error Classification"]
        Sub["Substitution:<br/>'book' → 'cook'<br/>(1 error)"]
        Del["Deletion:<br/>missing 'a'<br/>(1 error)"]
        Ins["Insertion:<br/>added 'the'<br/>(1 error)"]
    end
    
    subgraph Calc["WER Calculation"]
        Total["total_errors = 3"]
        Words["reference_words = 6"]
        WER["WER = 3/6 = 50.0%"]
    end
    
    R1 --> Sub
    H1 --> Sub
    R1 --> Del
    H1 --> Ins
    
    Sub --> Total
    Del --> Total
    Ins --> Total
    
    Total --> WER
    Words --> WER
```

**Error Classification Example**

### The WER Formula

```
WER = (substitutions + deletions + insertions) / reference_words
```

Where:
- `substitutions`: Words changed to different words
- `deletions`: Words missing from the hypothesis
- `insertions`: Extra words added in the hypothesis
- `reference_words`: Total words in the normalized reference text

**Important**: WER is calculated per sample, then aggregated across samples to produce service-level statistics (mean WER, pooled WER).

**Sources:** [README.md:129-144](), [docs/analysis.md:248-263]()

---

## Database Schema for WER Results

The evaluation results are stored in two tables: one for quantitative metrics, one for qualitative traces.

### wer_metrics Table

```mermaid
erDiagram
    wer_metrics {
        text sample_id PK
        text service_name PK
        text model_name "nullable"
        real wer "percentage (0.0 to 100.0)"
        integer substitutions
        integer deletions
        integer insertions
        integer reference_words
        text normalized_reference
        text normalized_hypothesis
        text created_at "ISO timestamp"
    }
    
    samples {
        text sample_id PK
        text audio_path
        real duration_seconds
    }
    
    benchmark_results {
        text sample_id FK
        text service_name FK
        text transcription
        real ttfb_seconds
    }
    
    ground_truths {
        text sample_id FK
        text transcription
        text original_text "AI-generated text"
    }
    
    wer_metrics ||--|| samples : "references"
    wer_metrics ||--|| benchmark_results : "evaluates"
    wer_metrics ||--|| ground_truths : "compares_to"
```

**WER Metrics Database Schema**

The `wer_metrics` table stores:
- **Composite primary key**: `(sample_id, service_name)` allows one WER calculation per service per sample
- **WER percentage**: Final calculated WER as a float (0.0 = perfect, 100.0 = completely wrong)
- **Error breakdown**: Individual counts of substitutions, deletions, insertions
- **Reference metadata**: Word count and normalized texts for verification
- **Timestamp**: When the calculation was performed

### semantic_wer_traces Table

```mermaid
erDiagram
    semantic_wer_traces {
        integer id PK
        text sample_id FK
        text service_name FK
        text model_name "nullable"
        text normalized_reference
        text normalized_hypothesis
        text reasoning "Claude full response"
        text claude_model "e.g., claude-3-5-sonnet"
        text created_at "ISO timestamp"
    }
    
    wer_metrics {
        text sample_id FK
        text service_name FK
    }
    
    semantic_wer_traces ||--|| wer_metrics : "explains"
```

**Semantic WER Traces Schema**

The `semantic_wer_traces` table stores:
- **Full Claude reasoning**: Complete response including step-by-step analysis
- **Input texts**: The exact normalized texts sent to Claude
- **Model information**: Which Claude model version performed the evaluation
- **Debugging data**: Used to understand why specific WER scores were calculated

This trace data is critical for:
- Debugging unexpected WER scores
- Improving the evaluation prompt
- Provider verification (showing exact reasoning for disputes)
- Auditing evaluation quality

**Sources:** [README.md:214-220](), [docs/cli.md:473-488]()

---

## Running WER Evaluation

### The `wer` Command

```mermaid
graph TB
    subgraph Input["Input Selection"]
        Services["--services<br/>Which services to evaluate"]
        Model["--model<br/>Filter by model name"]
        Force["--force-recalculate<br/>Delete existing metrics"]
        Test["--test<br/>Use test database"]
    end
    
    subgraph Query["Query Phase"]
        FindPairs["Query database for:<br/>(benchmark_results + ground_truths)<br/>WHERE no wer_metrics exists"]
        FilterExisting["Skip if metrics exist<br/>(unless --force)"]
    end
    
    subgraph Process["Processing Loop"]
        Batch["Process in batches"]
        Normalize["Normalize reference & hypothesis"]
        CallClaude["Call Claude API<br/>(semantic comparison)"]
        ParseResponse["Parse error counts<br/>from Claude response"]
        Calculate["Calculate WER percentage"]
    end
    
    subgraph Store["Storage Phase"]
        SaveMetrics["INSERT into wer_metrics<br/>(wer, errors, words)"]
        SaveTrace["INSERT into semantic_wer_traces<br/>(reasoning, normalized_texts)"]
    end
    
    Services --> FindPairs
    Model --> FindPairs
    Force --> FilterExisting
    Test --> FindPairs
    
    FindPairs --> FilterExisting
    FilterExisting --> Batch
    
    Batch --> Normalize
    Normalize --> CallClaude
    CallClaude --> ParseResponse
    ParseResponse --> Calculate
    
    Calculate --> SaveMetrics
    CallClaude --> SaveTrace
    
    style SaveMetrics fill:#f9f9f9
    style SaveTrace fill:#f9f9f9
```

**WER Command Execution Flow**

### Command Syntax

```bash
# Calculate for all services with results
uv run stt-benchmark wer

# Calculate for specific services
uv run stt-benchmark wer --services deepgram,openai

# Force recalculation (delete and recalculate)
uv run stt-benchmark wer --force-recalculate

# Calculate on test database
uv run stt-benchmark wer --test
```

### Command Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--services` | TEXT | all | Comma-separated service names or 'all' |
| `--model` | TEXT | - | Filter to specific model name |
| `--force-recalculate` | BOOL | False | Delete existing metrics and recalculate |
| `--test` | BOOL | False | Use `test_results.db` instead of `results.db` |

### Typical Runtimes

| Dataset Size | Approximate Time |
|--------------|------------------|
| 100 samples | 30-60 seconds |
| 500 samples | 2-5 minutes |
| 1000 samples | 5-10 minutes |

Runtime depends on:
- Claude API rate limits
- Text length (longer texts take longer to evaluate)
- Network latency

**Sources:** [docs/cli.md:319-366]()

---

## Skip-Existing Behavior

By default, the `wer` command **skips samples that already have WER metrics**. This allows incremental evaluation:

```bash
# Day 1: Calculate WER for 100 samples
uv run stt-benchmark wer --services deepgram

# Day 2: Add 100 more samples and run again
# Only new samples are evaluated
uv run stt-benchmark wer --services deepgram
```

To force recalculation (e.g., after updating ground truth):

```bash
# Delete existing metrics and recalculate
uv run stt-benchmark wer --services deepgram --force-recalculate
```

**Sources:** [docs/cli.md:333-350]()

---

## Use Cases for Force Recalculation

| Scenario | Command |
|----------|---------|
| Updated ground truth with corrections | `wer --force-recalculate` |
| Changed normalization logic | `wer --force-recalculate` |
| Improved Claude prompt | `wer --force-recalculate` |
| Provider disputes WER score | `wer --services <provider> --force-recalculate` |
| Testing different Claude models | `wer --force-recalculate` |

**Sources:** [docs/cli.md:617-628]()

---

## Understanding WER Results

### Result Aggregation

The system calculates both **per-sample WER** and **aggregated statistics**:

| Metric | Formula | When to Use |
|--------|---------|-------------|
| **Mean WER** | `avg(wer)` across samples | Quick comparison, but sensitive to outliers |
| **Pooled WER** | `sum(errors) / sum(reference_words)` | More stable, weights longer utterances more |
| **Median WER** | 50th percentile | Typical performance, ignores outliers |
| **Perfect %** | `count(wer == 0) / total` | Percentage of flawless transcriptions |

### Example Output

```bash
$ uv run stt-benchmark report

Service Comparison
┏━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Service    ┃ Transcripts┃ Perfect ┃ WER Mean ┃ Pooled WER ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━┩
│ deepgram   │ 998/1000   │  76.5%  │   1.71%  │    1.62%   │
│ assemblyai │ 998/1000   │  66.8%  │   3.49%  │    3.02%   │
└────────────┴────────────┴─────────┴──────────┴────────────┘
```

**Sources:** [docs/cli.md:406-417](), [docs/analysis.md:248-263]()

---

## Quality Interpretation

For detailed interpretation of WER percentages, see [WER Quality Tiers](#5.3). Quick reference:

| WER Range | Quality | Suitable For |
|-----------|---------|--------------|
| < 3% | Excellent | Production voice agents |
| 3-5% | Good | Most applications |
| 5-10% | Fair | Non-critical use cases |
| > 10% | Poor | Needs improvement |

**Sources:** [docs/analysis.md:249-256](), [README.md:36-48]()

---

## Debugging WER Calculations

### Inspecting Semantic Traces

To understand why a specific sample received a particular WER score:

```sql
-- Query semantic traces for a sample
SELECT 
  service_name,
  wer,
  substitutions,
  deletions,
  insertions,
  reasoning
FROM wer_metrics
JOIN semantic_wer_traces USING (sample_id, service_name)
WHERE sample_id = 'f3464b75';
```

The `reasoning` field contains Claude's full analysis, including:
- Step-by-step comparison of normalized texts
- Explanation of which differences were ignored
- Justification for each error counted
- Overall assessment

### Viewing Worst Samples

```bash
# Show 10 samples with highest WER for deepgram
uv run stt-benchmark report --service deepgram --errors 10
```

This helps identify:
- Audio quality issues
- Accent or dialect handling problems
- Service-specific failure modes
- Potential ground truth errors

**Sources:** [docs/analysis.md:186-197](), [docs/cli.md:394-397]()

---

## Test vs Production Databases

The `--test` flag routes WER calculations to a separate database:

```bash
# Calculate WER on test data
uv run stt-benchmark wer --test

# View test results
uv run stt-benchmark report --test
```

**Important**: Test database does not automatically share ground truth with production. You must explicitly import ground truth to test database:

```bash
# Import ground truth to test database
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/<run_id>.jsonl \
  --test
```

This isolation prevents test experiments from corrupting production benchmarks.

**Sources:** [docs/cli.md:519-576]()

---

## Summary

Semantic WER evaluation provides accuracy metrics that reflect real-world LLM agent performance by:

1. **Normalizing** both reference and hypothesis to standard format
2. **Using Claude** to determine semantic equivalence rather than string matching
3. **Classifying errors** by semantic impact (not surface differences)
4. **Storing full traces** for transparency and debugging
5. **Aggregating metrics** across samples for service comparison

The system balances automation (Claude evaluation) with auditability (stored reasoning traces) to provide trustworthy accuracy measurements for voice agent applications.

For implementation details on specific aspects:
- Error classification rules: [What Semantic WER Measures](#5.1)
- Claude prompt design: [Claude-Based Evaluation](#5.2)
- Score interpretation: [WER Quality Tiers](#5.3)

**Sources:** [README.md:129-144](), [docs/cli.md:319-366](), [docs/analysis.md:125-153]()

---

# Page: What Semantic WER Measures

# What Semantic WER Measures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



This page explains what errors are counted and what is ignored when calculating Semantic Word Error Rate (WER) for STT benchmarking. This measurement differs fundamentally from traditional WER by focusing on semantic meaning rather than literal text matching.

For information about how Claude performs the evaluation, see [Claude-Based Evaluation](#5.2). For guidance on interpreting WER scores, see [WER Quality Tiers](#5.3). For the command-line interface to calculate WER, see [wer command](#3.4).

---

## Purpose of Semantic WER

**Traditional WER** counts every character-level difference as an error. The transcription "I'm gonna go" compared to "I am going to go" produces a WER of 66.7% (4 errors / 6 reference words), even though both sentences convey identical meaning.

**Semantic WER** evaluates whether transcription differences would impact a downstream LLM agent's understanding. Surface-level variations that preserve meaning are ignored, while changes that alter intent or introduce factual errors are counted.

**Sources:** [README.md:129-142](), [docs/cli.md:352-366]()

---

## Semantic vs Traditional WER Comparison

```mermaid
graph TB
    subgraph "Input"
        Reference["Reference (Ground Truth):<br/>\"I'm gonna call you back, okay?\""]
        Hypothesis["Hypothesis (STT Output):<br/>\"I am going to call you back okay\""]
    end
    
    subgraph "Traditional WER"
        TradNorm["Character-level comparison"]
        TradErrors["Errors detected:<br/>• gonna → going to (2 substitutions)<br/>• comma → missing (1 deletion)<br/>• ? → missing (1 deletion)"]
        TradScore["WER = 4 errors / 8 words = 50%"]
    end
    
    subgraph "Semantic WER"
        SemNorm["Semantic meaning comparison"]
        SemIgnored["Ignored differences:<br/>• Contractions (I'm → I am)<br/>• Colloquialisms (gonna → going to)<br/>• Punctuation (comma, question mark)"]
        SemScore["WER = 0 errors / 7 words = 0%<br/>(Perfect transcription)"]
    end
    
    Reference --> TradNorm
    Hypothesis --> TradNorm
    TradNorm --> TradErrors
    TradErrors --> TradScore
    
    Reference --> SemNorm
    Hypothesis --> SemNorm
    SemNorm --> SemIgnored
    SemIgnored --> SemScore
    
    style SemScore fill:#e1ffe1
    style TradScore fill:#ffe1e1
```

**Sources:** [README.md:129-142]()

---

## What Counts as Errors

Semantic WER counts errors that would cause an LLM agent to misunderstand the user's intent or extract incorrect information.

| Error Type | Description | Example |
|------------|-------------|---------|
| **Meaning-changing substitutions** | Words replaced with different meanings | "increase" → "decrease" |
| **Nonsense/hallucinations** | Words that were not spoken | "Please call" → "Please call the doctor" |
| **Missing critical words** | Omissions that change intent | "Do not press" → "Do press" |
| **Wrong names** | Incorrect proper nouns | "John" → "Joan" |
| **Wrong numbers** | Incorrect numeric values | "three hundred" → "three thousand" |
| **Negation errors** | Reversed meaning through negation | "I can help" → "I can't help" |
| **Factual errors** | Incorrect domain-specific terms | "debit card" → "credit card" |

### Error Classification

Errors are classified into three categories, stored in the `wer_metrics` table:

```mermaid
graph LR
    subgraph "Error Types"
        Substitutions["Substitutions<br/>(wrong words)"]
        Deletions["Deletions<br/>(missing words)"]
        Insertions["Insertions<br/>(extra words)"]
    end
    
    subgraph "Database Storage"
        WERMetrics["wer_metrics table:<br/>• substitutions<br/>• deletions<br/>• insertions<br/>• reference_words"]
    end
    
    subgraph "WER Calculation"
        Formula["total_errors = S + D + I<br/>WER = total_errors / reference_words"]
    end
    
    Substitutions --> WERMetrics
    Deletions --> WERMetrics
    Insertions --> WERMetrics
    WERMetrics --> Formula
```

**Sources:** [README.md:135-142](), [docs/cli.md:354-359]()

---

## What is Ignored

These differences do not count as errors because they preserve the semantic meaning:

| Ignored Category | Description | Examples |
|------------------|-------------|----------|
| **Punctuation** | All punctuation marks | `"Hello."` vs `"Hello"` |
| **Capitalization** | Upper/lower case differences | `"Apple"` vs `"apple"` |
| **Contractions** | Expanded vs contracted forms | `"don't"` vs `"do not"` |
| | | `"I'm"` vs `"I am"` |
| | | `"gonna"` vs `"going to"` |
| **Singular/plural** | Number agreement variations | `"license"` vs `"licenses"` |
| | | `"dollar"` vs `"dollars"` |
| **Filler words** | Non-semantic vocal fillers | `"um"`, `"uh"`, `"like"` |
| **Number formats** | Written vs numeric forms | `"3"` vs `"three"` |
| | | `"100"` vs `"one hundred"` |
| **Equivalent phrasings** | Semantically identical alternatives | `"a lot of"` vs `"many"` |
| | | `"sort of"` vs `"kind of"` |

### Normalization Examples

Before comparison, both reference and hypothesis are normalized. Here are the transformations:

```mermaid
graph TB
    subgraph "Raw Transcriptions"
        Raw1["Ground Truth:<br/>\"Hi! I'm gonna need 3 licenses, please.\""]
        Raw2["STT Output:<br/>\"Hi I am going to need three licenses please\""]
    end
    
    subgraph "Normalization Process"
        Norm["• Remove punctuation<br/>• Lowercase<br/>• Expand contractions<br/>• Normalize numbers<br/>• Remove fillers"]
    end
    
    subgraph "Normalized Forms"
        Norm1["\"hi i am going to need three licenses please\""]
        Norm2["\"hi i am going to need three licenses please\""]
    end
    
    subgraph "Semantic Comparison"
        Compare["Claude evaluates:<br/>Semantic equivalence = TRUE<br/>WER = 0%"]
    end
    
    Raw1 --> Norm
    Raw2 --> Norm
    Norm --> Norm1
    Norm --> Norm2
    Norm1 --> Compare
    Norm2 --> Compare
```

**Sources:** [README.md:135-142](), [docs/cli.md:360-366]()

---

## The WER Formula

Semantic WER is calculated using the standard WER formula, but applied to semantically-significant errors only:

```
WER = (Substitutions + Deletions + Insertions) / Reference_Words
```

**Example calculation:**

| Field | Value |
|-------|-------|
| Ground truth | "Can you turn on the lights please" |
| STT output | "Can you turn off the lights" |
| Substitutions | 1 ("on" → "off") |
| Deletions | 1 ("please" missing) |
| Insertions | 0 |
| Reference words | 7 |
| **WER** | **(1 + 1 + 0) / 7 = 28.6%** |

### Database Schema

WER metrics are stored in the `wer_metrics` table with full error breakdowns:

```mermaid
erDiagram
    wer_metrics {
        int id PK
        string sample_id FK
        string service_name
        float wer "Final WER percentage"
        int substitutions "S in formula"
        int deletions "D in formula"
        int insertions "I in formula"
        int reference_words "Denominator"
        string normalized_reference "After normalization"
        string normalized_hypothesis "After normalization"
    }
    
    semantic_wer_traces {
        int id PK
        string sample_id FK
        string service_name
        text reasoning "Claude's reasoning"
        text prompt_used "Full prompt sent"
    }
    
    wer_metrics ||--|| semantic_wer_traces : "references"
```

**Sources:** [README.md:214-220]()

---

## Concrete Examples

### Example 1: Perfect Match (0% WER)

| Field | Value |
|-------|-------|
| Ground truth | `"I'm gonna call you back, okay?"` |
| STT output | `"I am going to call you back okay"` |
| Analysis | All differences are superficial:<br/>• Contraction expanded ("I'm" → "I am")<br/>• Colloquialism normalized ("gonna" → "going to")<br/>• Punctuation removed |
| **WER** | **0%** |

### Example 2: Semantic Error (14.3% WER)

| Field | Value |
|-------|-------|
| Ground truth | `"Turn on the bedroom lights"` |
| STT output | `"Turn off the bedroom lights"` |
| Analysis | Critical substitution:<br/>• "on" → "off" (opposite meaning)<br/>This changes the user's intent |
| Errors | 1 substitution / 5 words |
| **WER** | **20%** |

### Example 3: Hallucination (25% WER)

| Field | Value |
|-------|-------|
| Ground truth | `"Set a timer"` |
| STT output | `"Set a timer for five minutes"` |
| Analysis | Extra words added:<br/>• "for five minutes" was not spoken<br/>This adds information the user didn't provide |
| Errors | 3 insertions / 3 words |
| **WER** | **100%** (note: can exceed 100%) |

### Example 4: Number Format (0% WER)

| Field | Value |
|-------|-------|
| Ground truth | `"I need three hundred dollars"` |
| STT output | `"I need 300 dollars"` |
| Analysis | Number format variation:<br/>• "three hundred" vs "300" are equivalent<br/>• Both normalize to the same form |
| **WER** | **0%** |

**Sources:** [README.md:135-142](), [docs/cli.md:352-366]()

---

## Comparison with Traditional WER

Traditional WER would count all character-level differences:

```mermaid
graph TB
    subgraph "Input Example"
        Ex["Ground Truth: \"I'm gonna call you, okay?\"<br/>STT Output: \"I am going to call you okay\""]
    end
    
    subgraph "Traditional WER Calculation"
        T1["Step 1: Character alignment"]
        T2["Step 2: Count every difference<br/>• I'm → I am (1 word change)<br/>• gonna → going to (2 words)<br/>• comma removed (punctuation)<br/>• ? removed (punctuation)"]
        T3["Errors: 3 word-level differences<br/>Reference: 6 words<br/>WER = 50%"]
    end
    
    subgraph "Semantic WER Calculation"
        S1["Step 1: Normalize both texts<br/>\"i am going to call you okay\"<br/>\"i am going to call you okay\""]
        S2["Step 2: Semantic comparison<br/>No meaning difference detected"]
        S3["Errors: 0<br/>Reference: 6 words<br/>WER = 0%"]
    end
    
    Ex --> T1
    T1 --> T2
    T2 --> T3
    
    Ex --> S1
    S1 --> S2
    S2 --> S3
    
    style T3 fill:#ffe1e1
    style S3 fill:#e1ffe1
```

**Key insight:** Traditional WER optimizes for verbatim accuracy. Semantic WER optimizes for whether an LLM agent would understand the user's intent correctly.

**Sources:** [README.md:129-142]()

---

## Normalization Process

Both ground truth and STT transcriptions are normalized before semantic comparison. The normalized forms are stored in `wer_metrics.normalized_reference` and `wer_metrics.normalized_hypothesis` for transparency.

```mermaid
graph LR
    subgraph "Text Normalization Pipeline"
        Input["Raw Text"]
        Step1["Remove punctuation"]
        Step2["Convert to lowercase"]
        Step3["Expand contractions"]
        Step4["Normalize numbers"]
        Step5["Remove filler words"]
        Output["Normalized Text"]
    end
    
    Input --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Output
```

### Normalization Examples

| Raw Text | Normalized Text |
|----------|----------------|
| `"Hello! How're you?"` | `"hello how are you"` |
| `"I'll call @ 3 PM."` | `"i will call at three pm"` |
| `"Um, give me, like, 5 mins?"` | `"give me five mins"` |
| `"It's $100, isn't it?"` | `"it is one hundred dollars is it not"` |

Both the reference and hypothesis undergo identical normalization before being sent to Claude for semantic comparison.

**Sources:** [README.md:135-142]()

---

## Storage and Traceability

Semantic WER evaluation results are stored with complete transparency:

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `wer_metrics` | WER scores and error breakdown | `wer`, `substitutions`, `deletions`, `insertions`, `reference_words`, `normalized_reference`, `normalized_hypothesis` |
| `semantic_wer_traces` | Full Claude reasoning | `reasoning`, `prompt_used` |

This dual storage enables:
- **Verification:** Review Claude's reasoning for any sample
- **Debugging:** Understand why a specific WER was assigned
- **Auditability:** See exactly what was compared (normalized forms)
- **Reproducibility:** Re-run evaluation with saved prompts

**Sources:** [README.md:214-220]()

---

## Use Cases for Semantic WER

Semantic WER is specifically designed for evaluating STT in conversational AI applications where:

1. **LLM understanding matters:** The transcription feeds into an LLM that interprets user intent
2. **Exact words don't matter:** "Call me back" vs "Call me" matters; "gonna" vs "going to" doesn't
3. **Production relevance:** Errors that break user experience are counted; cosmetic differences are ignored
4. **Quality assessment:** Comparing STT services for real-world voice agent deployments

For traditional ASR benchmarking where verbatim accuracy matters (transcription services, legal dictation), traditional WER is more appropriate.

**Sources:** [README.md:48-50](), [docs/analysis.md:148-150]()

---

# Page: Claude-Based Evaluation

# Claude-Based Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



This page explains how the system uses Anthropic's Claude API to perform semantic comparison between ground truth transcriptions and STT service outputs. The evaluation determines which word differences constitute meaningful errors versus superficial variations that don't affect semantic understanding.

For an explanation of what semantic WER measures and which types of differences are counted as errors, see [What Semantic WER Measures](#5.1). For guidance on interpreting WER scores, see [WER Quality Tiers](#5.3).

---

## Overview

The semantic WER calculation relies on Claude 3.5 Sonnet to perform intelligent comparison between normalized reference and hypothesis texts. Unlike traditional WER (which counts every character difference), Claude evaluates whether each difference would impact an LLM agent's understanding of the user's intent.

**Key characteristics:**
- **Model**: `claude-3-5-sonnet-20241022` via Anthropic API
- **Input**: Normalized ground truth and STT transcription pairs
- **Output**: Error counts (substitutions, deletions, insertions) and detailed reasoning
- **Persistence**: WER metrics stored in `wer_metrics` table, reasoning traces in `semantic_wer_traces` table
- **Performance**: ~30-60 seconds per 100 samples per service

Sources: [README.md:129-142](), [docs/analysis.md:125-153](), [docs/cli.md:318-366]()

---

## Semantic Comparison Architecture

### Claude Integration Flow

```mermaid
graph TB
    subgraph "Input Preparation"
        GT["Ground Truth<br/>(ground_truths table)"]
        Hyp["STT Transcription<br/>(benchmark_results table)"]
        Norm["Normalization Function<br/>normalize_text()"]
    end
    
    subgraph "Claude API Integration"
        ClaudeClient["Anthropic Client<br/>anthropic.Anthropic()"]
        Prompt["Semantic WER Prompt<br/>System + User messages"]
        Model["claude-3-5-sonnet-20241022"]
    end
    
    subgraph "Response Processing"
        Parse["JSON Response Parser<br/>Extract error counts"]
        Validate["Response Validator<br/>Check structure"]
    end
    
    subgraph "Storage Layer"
        WERMetrics["wer_metrics table<br/>- sample_id<br/>- service_name<br/>- wer<br/>- substitutions<br/>- deletions<br/>- insertions<br/>- reference_words"]
        
        Traces["semantic_wer_traces table<br/>- sample_id<br/>- service_name<br/>- claude_response<br/>- created_at"]
    end
    
    GT --> Norm
    Hyp --> Norm
    
    Norm --> Prompt
    Prompt --> ClaudeClient
    ClaudeClient --> Model
    
    Model --> Parse
    Parse --> Validate
    
    Validate --> WERMetrics
    Validate --> Traces
    
    style Model fill:#f0e1ff
    style WERMetrics fill:#ffe1e1
    style Traces fill:#fff4e1
```

**Semantic Comparison Workflow**

The system performs semantic WER calculation through a multi-stage pipeline that transforms raw transcription pairs into structured error metrics while preserving complete audit trails.

Sources: [README.md:214-220](), [docs/cli.md:318-366]()

---

## Normalization Layer

Before semantic comparison, both the ground truth reference and the STT hypothesis undergo text normalization. This preprocessing step removes superficial differences that should not affect WER calculation.

### Normalization Process

| Transformation | Example | Purpose |
|----------------|---------|---------|
| **Lowercase** | "Hello" → "hello" | Ignore capitalization |
| **Strip punctuation** | "wait, what?" → "wait what" | Ignore punctuation marks |
| **Expand contractions** | "don't" → "do not" | Standardize contracted forms |
| **Remove filler words** | "um, well, uh" → "" | Ignore speech disfluencies |
| **Normalize numbers** | "3" → "three" | Standardize number representations |
| **Trim whitespace** | "  hello  " → "hello" | Remove extra spaces |

The normalized texts are stored in the database alongside the original texts, providing transparency for WER calculation verification.

**Database Storage:**

```mermaid
erDiagram
    wer_metrics {
        text sample_id PK
        text service_name PK
        real wer
        text normalized_reference
        text normalized_hypothesis
        int substitutions
        int deletions
        int insertions
        int reference_words
    }
    
    semantic_wer_traces {
        text sample_id PK
        text service_name PK
        text claude_response
        text created_at
    }
```

**Normalized Text Storage**

Both normalized reference and hypothesis are persisted in `wer_metrics` table, enabling providers to independently verify WER calculations without re-running normalization.

Sources: [README.md:135-141](), [docs/cli.md:475-488]()

---

## Claude Prompt Engineering

The semantic comparison prompt instructs Claude to distinguish between meaningful errors and acceptable variations. The prompt is carefully engineered to produce consistent, structured responses.

### Prompt Structure

The system sends Claude a structured request with:

1. **System Message**: Defines Claude's role as a semantic WER evaluator
2. **User Message**: Contains:
   - The normalized reference text (ground truth)
   - The normalized hypothesis text (STT output)
   - Explicit instructions on what counts as errors
   - Expected JSON response format

### Evaluation Rules Embedded in Prompt

**Explicitly Ignored (not errors):**
- Punctuation differences (already normalized)
- Capitalization differences (already normalized)
- Contractions vs expansions (already normalized)
- Singular/plural variations ("license" ↔ "licenses")
- Filler word omissions ("um", "uh", "like")
- Number format equivalence (already normalized)
- Semantically equivalent phrasings ("going to" ↔ "gonna")

**Explicitly Counted as Errors:**
- Word substitutions that change meaning
- Hallucinated or nonsense words
- Missing critical words that alter intent
- Wrong names, numbers, or negations
- Factual errors that would mislead an LLM

### Response Format

Claude is instructed to return a JSON object with this exact structure:

```json
{
  "substitutions": <int>,
  "deletions": <int>,
  "insertions": <int>,
  "reasoning": "<string explaining the analysis>"
}
```

The reasoning field contains Claude's step-by-step analysis, which is preserved in the `semantic_wer_traces` table for debugging and transparency.

Sources: [README.md:133-141](), [docs/cli.md:352-365]()

---

## API Configuration and Error Handling

### Anthropic Client Initialization

The system requires `ANTHROPIC_API_KEY` in the environment or `.env` file. The client is initialized lazily when the `wer` command is executed.

**Required Environment Variable:**
```bash
ANTHROPIC_API_KEY=sk-ant-...
```

### Rate Limiting and Retries

The semantic WER calculation processes samples sequentially to avoid rate limit issues with the Anthropic API. For large datasets (1000+ samples), this means:

- **Typical runtime**: 30-60 seconds per 100 samples
- **Sequential processing**: One sample at a time per service
- **No parallel requests**: Prevents rate limiting

### Error Handling Strategy

| Error Type | Handling | Impact |
|------------|----------|--------|
| **API timeout** | Skip sample, log error | Sample excluded from WER metrics |
| **Invalid JSON response** | Skip sample, log raw response | Sample excluded, trace saved |
| **Rate limit hit** | Exponential backoff, retry | Automatic recovery |
| **Missing ground truth** | Skip sample | No WER calculation possible |
| **Missing transcription** | Skip sample | No WER calculation possible |

Failed calculations do not block the overall process—the command continues with remaining samples and reports completion statistics.

Sources: [docs/cli.md:504-512](), [docs/analysis.md:125-153]()

---

## Reasoning Trace Storage

One of the key features of the semantic WER system is complete transparency through reasoning trace storage. Every Claude API response is preserved in the database.

### semantic_wer_traces Table Schema

```mermaid
erDiagram
    semantic_wer_traces {
        text sample_id PK
        text service_name PK
        text claude_response "Full JSON response"
        text created_at "ISO timestamp"
    }
    
    wer_metrics {
        text sample_id PK
        text service_name PK
        real wer
        int substitutions
        int deletions
        int insertions
        int reference_words
    }
    
    semantic_wer_traces ||--|| wer_metrics : "same_key"
```

**Reasoning Trace Relationship**

Each WER metric has a corresponding reasoning trace that explains how Claude arrived at the error counts.

### Use Cases for Reasoning Traces

1. **Debugging WER calculations**: Review Claude's analysis for unexpected results
2. **Provider verification**: Show providers exactly why errors were counted
3. **Prompt iteration**: Analyze patterns in Claude's reasoning to improve prompts
4. **Quality assurance**: Spot-check whether Claude is applying rules consistently
5. **Dispute resolution**: Reference specific reasoning for contested samples

### Accessing Reasoning Traces

Reasoning traces can be queried from the database:

```sql
SELECT s.sample_id, s.audio_file_path, 
       w.wer, w.substitutions, w.deletions, w.insertions,
       t.claude_response
FROM samples s
JOIN wer_metrics w ON s.sample_id = w.sample_id
JOIN semantic_wer_traces t ON s.sample_id = t.sample_id 
                           AND w.service_name = t.service_name
WHERE w.service_name = 'deepgram'
ORDER BY w.wer DESC
LIMIT 10;
```

This query retrieves the worst samples for a service along with Claude's reasoning for why they scored poorly.

Sources: [README.md:214-220](), [docs/cli.md:221]()

---

## WER Calculation Formula

After Claude returns error counts, the system calculates WER using the standard formula:

```
WER = (substitutions + deletions + insertions) / reference_words
```

Where:
- **substitutions**: Words that were replaced with different words
- **deletions**: Words from reference that are missing in hypothesis
- **insertions**: Extra words in hypothesis not in reference
- **reference_words**: Total word count in normalized reference text

The result is stored as a decimal (0.0351 for 3.51% WER) and can be converted to percentage for display.

### Error Count Example

```
Reference:  "please resume the podcast"
Hypothesis: "please play the podcast"

Normalized Reference:  "please resume the podcast"
Normalized Hypothesis: "please play the podcast"

Claude Analysis:
- Substitutions: 1 (resume → play)
- Deletions: 0
- Insertions: 0
- Reference Words: 4

WER = (1 + 0 + 0) / 4 = 0.25 = 25.0%
```

Sources: [README.md:42-46]()

---

## Command Usage

### Basic WER Calculation

Calculate semantic WER for all services with benchmark results:

```bash
uv run stt-benchmark wer
```

This processes all services that have both benchmark transcriptions and ground truth available.

### Service-Specific Calculation

Calculate WER for specific services only:

```bash
uv run stt-benchmark wer --services deepgram,openai
```

### Force Recalculation

When ground truth has been updated or corrected, force WER recalculation by deleting existing metrics:

```bash
uv run stt-benchmark wer --force-recalculate
```

This is necessary because the system skips samples that already have WER metrics to avoid redundant API calls.

### Test Database Usage

Calculate WER on test database (requires ground truth imported to test database):

```bash
uv run stt-benchmark wer --test
```

Sources: [docs/cli.md:318-366](), [docs/analysis.md:125-153]()

---

## Performance Characteristics

### Processing Speed

| Sample Count | Estimated Time | Notes |
|--------------|----------------|-------|
| 10 samples | 3-6 seconds | Quick testing |
| 100 samples | 30-60 seconds | Typical batch |
| 1000 samples | 5-10 minutes | Full benchmark |

Processing is sequential to avoid API rate limits. Total time scales linearly with sample count.

### API Cost Considerations

Using Claude 3.5 Sonnet for semantic WER evaluation incurs API costs:

- **Input tokens**: ~200-400 tokens per comparison (normalized texts + prompt)
- **Output tokens**: ~50-150 tokens per comparison (error counts + reasoning)
- **Per-sample cost**: ~$0.0015-0.003 (varies with text length)
- **1000 samples**: ~$1.50-3.00 in API costs

The reasoning traces add minimal cost but provide significant debugging value.

### Comparison with Traditional WER

| Metric | Traditional WER | Semantic WER (Claude) |
|--------|----------------|----------------------|
| **Processing time** | <1 second | 30-60 seconds per 100 samples |
| **Cost** | Free (local) | ~$0.0015-0.003 per sample |
| **Accuracy for voice agents** | Poor (over-penalizes) | Excellent (context-aware) |
| **Determinism** | 100% deterministic | ~99% consistent (LLM variance) |
| **Reasoning transparency** | N/A | Full trace preserved |

The trade-off of slower speed and API cost is justified by the dramatically improved accuracy for evaluating STT quality in conversational AI applications.

Sources: [docs/analysis.md:125-153](), [README.md:133-141]()

---

## Verification and Debugging

### Verifying WER Calculations

Providers can verify WER calculations using the `export` command, which includes normalized texts:

```bash
uv run stt-benchmark export -s deepgram
```

The export includes:
- Original ground truth and transcription
- Normalized reference and hypothesis (used for WER calculation)
- Error counts returned by Claude
- Final WER percentage

Providers can re-run their own semantic comparison on the normalized texts to verify results.

### Debugging High WER Samples

For samples with unexpectedly high WER:

1. **Review reasoning trace**: Check Claude's analysis in `semantic_wer_traces`
2. **Check normalization**: Verify normalized texts look correct
3. **Listen to audio**: Confirm ground truth accuracy
4. **Compare with traditional WER**: See if error pattern matches

Example debugging query:

```sql
SELECT 
    s.sample_id,
    w.wer,
    w.normalized_reference,
    w.normalized_hypothesis,
    t.claude_response
FROM samples s
JOIN wer_metrics w ON s.sample_id = w.sample_id
JOIN semantic_wer_traces t ON s.sample_id = t.sample_id 
                           AND w.service_name = t.service_name
WHERE w.service_name = 'deepgram' 
  AND w.wer > 0.10
ORDER BY w.wer DESC;
```

This retrieves all samples with >10% WER along with full context for investigation.

Sources: [docs/cli.md:426-499](), [README.md:214-220]()

---

## Integration with Workflow

The Claude-based evaluation fits into the overall benchmarking workflow at step 4:

```mermaid
graph LR
    Download["1. download<br/>Audio samples"]
    Run["2. run<br/>STT benchmarks"]
    GT["3. ground-truth<br/>Reference transcriptions"]
    WER["4. wer<br/>Claude evaluation"]
    Report["5. report<br/>Analysis"]
    
    Download --> Run
    Download --> GT
    Run --> WER
    GT --> WER
    WER --> Report
    
    style WER fill:#f0e1ff
```

**Workflow Integration**

Semantic WER calculation requires both benchmark results (from `run`) and ground truth transcriptions (from `ground-truth`) to be available.

The WER command can be re-run after ground truth corrections without re-running expensive STT benchmarks, making iterative quality improvement efficient.

Sources: [docs/cli.md:580-628](), [docs/analysis.md:1-13]()

---

# Page: WER Quality Tiers

# WER Quality Tiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)

</details>



This document defines the quality tier classification system for Word Error Rate (WER) percentages in STT benchmark results. These tiers provide a standardized framework for interpreting service accuracy and determining whether an STT provider meets requirements for production voice agents.

For information about how Semantic WER is calculated, see [Semantic WER Evaluation](#5). For guidance on using WER metrics in benchmarking workflows, see [Complete Benchmarking Workflow](#6.1).

---

## Quality Tier Classification

WER quality tiers categorize transcription accuracy into four levels based on semantic error rates:

| Tier | WER Range | Description | Practical Impact |
|------|-----------|-------------|------------------|
| **Excellent** | < 3% | Minimal errors | Production-ready for critical applications |
| **Good** | 3-5% | Occasional errors | Suitable for most voice agent deployments |
| **Fair** | 5-10% | Some accuracy issues | May require downstream error handling |
| **Poor** | > 10% | Significant errors | Likely to impact LLM agent understanding |

These thresholds are informed by real-world testing of STT services in conversational AI applications where semantic accuracy directly impacts downstream LLM performance.

**Sources:** [README.md:249-257](), [docs/analysis.md:249-257]()

---

## Quality Tier Boundaries

```mermaid
graph LR
    subgraph "WER Percentage Scale"
        Zero["0%<br/>Perfect"]
        Three["3%<br/>Threshold"]
        Five["5%<br/>Threshold"]
        Ten["10%<br/>Threshold"]
        High["20%+<br/>Unusable"]
    end
    
    subgraph "Quality Tiers"
        Excellent["Excellent Tier<br/>&lt; 3% WER<br/>Minimal errors"]
        Good["Good Tier<br/>3-5% WER<br/>Occasional errors"]
        Fair["Fair Tier<br/>5-10% WER<br/>Some issues"]
        Poor["Poor Tier<br/>&gt; 10% WER<br/>Significant errors"]
    end
    
    Zero --> Excellent
    Three --> Good
    Five --> Fair
    Ten --> Poor
    
    Excellent --> Three
    Good --> Five
    Fair --> Ten
    Poor --> High
```

This diagram shows how WER percentages map to quality tiers. The boundaries are designed to reflect meaningful differences in transcription quality that impact downstream voice agent performance.

**Sources:** [README.md:249-257](), [docs/analysis.md:249-257]()

---

## Excellent Tier (< 3% WER)

### Characteristics
- Less than 3% semantic word error rate
- Typically 60-85% of samples are perfect (0% WER)
- Errors are rare and usually minor substitutions
- Negligible impact on LLM agent understanding

### Example Services
Based on benchmark results in [README.md:9-20](), services in this tier include:
- `assemblyai`: 3.49% pooled WER (borderline)
- `azure`: 1.18% pooled WER
- `aws`: 1.75% pooled WER
- `deepgram`: 1.62% pooled WER
- `soniox`: 1.29% pooled WER
- `speechmatics`: 1.07% pooled WER

### Production Suitability
Excellent-tier services are suitable for:
- Customer-facing voice agents where accuracy is critical
- Medical, legal, or financial applications requiring high precision
- Use cases where transcription errors directly impact business outcomes
- Applications with minimal error tolerance

**Sources:** [README.md:9-20](), [README.md:249-257]()

---

## Good Tier (3-5% WER)

### Characteristics
- 3-5% semantic word error rate
- Typically 60-75% of samples are perfect (0% WER)
- Occasional errors that may require context to understand
- Minimal but noticeable impact on LLM comprehension

### Example Services
Based on benchmark results in [README.md:9-20](), services in this tier include:
- `google`: 2.85% pooled WER (upper excellent range)
- `openai`: 3.06% pooled WER
- `elevenlabs`: 3.12% pooled WER
- `cartesia`: 4.36% pooled WER

### Production Suitability
Good-tier services are suitable for:
- Most voice agent deployments
- General customer service applications
- Use cases where occasional errors are tolerable
- Applications with downstream error correction or confirmation flows

### Trade-offs
Services in this tier often provide faster latency than excellent-tier services. For example, from [README.md:9-20]():
- `openai`: 3.06% WER, 637ms P95 TTFS
- `deepgram`: 1.62% WER, 298ms P95 TTFS

The choice between good and excellent tiers often involves latency trade-offs visible in Pareto frontier analysis.

**Sources:** [README.md:9-20](), [README.md:249-257]()

---

## Fair Tier (5-10% WER)

### Characteristics
- 5-10% semantic word error rate
- Typically 50-70% of samples are perfect (0% WER)
- Noticeable errors that may confuse LLM agents
- Requires robust downstream error handling

### Production Considerations
Services in this tier may be acceptable for:
- Internal tools or prototypes
- Non-critical applications
- Use cases with human-in-the-loop validation
- Budget-constrained deployments

### Risks
- LLM agents may misinterpret user intent
- May require additional confirmation prompts
- Higher likelihood of conversation failures
- Potential for compounding errors in multi-turn conversations

**Sources:** [docs/analysis.md:249-257]()

---

## Poor Tier (> 10% WER)

### Characteristics
- Greater than 10% semantic word error rate
- Less than 60% of samples are perfect
- Frequent errors that significantly impact understanding
- Likely to cause LLM agent failures

### Production Suitability
Services in this tier are generally **not recommended** for production voice agents. Error rates above 10% indicate:
- Systematic issues with accent or audio quality handling
- Poor model performance on the test domain
- Potential service configuration problems

### Diagnostic Value
Poor-tier results can indicate:
- Service misconfiguration (check API keys, parameters)
- Model mismatch for audio characteristics
- Need for service-specific tuning or different model selection

**Sources:** [docs/analysis.md:249-257]()

---

## WER Metrics in Reports

### Service Comparison Table

The `report` command displays WER metrics in a comparison table showing quality tiers across services:

```bash
uv run stt-benchmark report
```

Output format from [README.md:9-20]():

```
| Service | Transcripts | Perfect | WER Mean | Pooled WER | TTFS Median | TTFS P95 | TTFS P99 |
|---------|-------------|---------|----------|------------|-------------|----------|----------|
| soniox  | 99.8%       | 84.1%   | 1.25%    | 1.29%      | 249ms       | 281ms    | 310ms    |
```

Key metrics for quality assessment:
- **Perfect**: Percentage of samples with 0% WER (excellent tier samples)
- **WER Mean**: Average WER across all samples
- **Pooled WER**: Weighted WER (total errors / total reference words) - more stable metric

### Database Storage

WER metrics are stored in the `wer_metrics` table with per-sample granularity:

```sql
-- Schema from storage layer
CREATE TABLE wer_metrics (
    sample_id TEXT,
    service_name TEXT,
    wer REAL,                  -- Semantic WER percentage (0.0-1.0)
    substitutions INTEGER,
    deletions INTEGER,
    insertions INTEGER,
    reference_words INTEGER,
    -- ... timestamps, indices
)
```

**Sources:** [README.md:9-20](), [README.md:214-221]()

---

## System Integration: Quality Tier Assignment

```mermaid
graph TB
    subgraph "WER Calculation Pipeline"
        BenchmarkDB["benchmark_results table<br/>STT transcriptions"]
        GroundTruthDB["ground_truths table<br/>Reference transcriptions"]
        WERCalc["wer command<br/>Semantic WER calculation"]
        ClaudeAPI["Claude API<br/>Semantic comparison"]
        WERMetrics["wer_metrics table<br/>Per-sample WER values"]
    end
    
    subgraph "Statistics Aggregation"
        StatsEngine["Statistics Engine<br/>stt_benchmark/analysis/statistics.py"]
        Aggregation["Aggregate metrics:<br/>• Mean WER<br/>• Pooled WER<br/>• Perfect count"]
    end
    
    subgraph "Quality Tier Classification"
        TierLogic["Implicit tier assignment<br/>Based on WER thresholds"]
        
        Excellent["Excellent: &lt; 3%"]
        Good["Good: 3-5%"]
        Fair["Fair: 5-10%"]
        Poor["Poor: &gt; 10%"]
    end
    
    subgraph "Presentation Layer"
        ReportCmd["report command<br/>Display aggregated metrics"]
        ComparisonTable["Service Comparison Table<br/>WER Mean, Pooled WER, Perfect %"]
        DetailedReport["Detailed Service Report<br/>validation_summary.txt"]
    end
    
    BenchmarkDB --> WERCalc
    GroundTruthDB --> WERCalc
    WERCalc --> ClaudeAPI
    ClaudeAPI --> WERMetrics
    
    WERMetrics --> StatsEngine
    StatsEngine --> Aggregation
    
    Aggregation --> TierLogic
    TierLogic --> Excellent
    TierLogic --> Good
    TierLogic --> Fair
    TierLogic --> Poor
    
    Excellent --> ReportCmd
    Good --> ReportCmd
    Fair --> ReportCmd
    Poor --> ReportCmd
    
    ReportCmd --> ComparisonTable
    ReportCmd --> DetailedReport
```

This diagram shows how WER values flow from calculation through aggregation to implicit tier classification in reports. The system does not explicitly store tier labels; instead, users interpret WER percentages using the tier framework.

**Sources:** [README.md:186-197](), [docs/analysis.md:159-174]()

---

## Choosing Quality Thresholds for Your Use Case

### Decision Framework

```mermaid
graph TD
    Start["Define your application<br/>requirements"]
    
    Critical{"Critical<br/>application?"}
    Budget{"Budget<br/>constraints?"}
    Latency{"Latency-sensitive?"}
    
    ExcellentRequired["Require: Excellent Tier<br/>&lt; 3% WER<br/>Accept higher latency"]
    GoodAcceptable["Accept: Good Tier<br/>3-5% WER<br/>Balance latency/accuracy"]
    FairAcceptable["Accept: Fair Tier<br/>5-10% WER<br/>Prioritize low latency"]
    Reconsider["Reconsider<br/>STT approach"]
    
    Start --> Critical
    Critical -->|Yes<br/>Medical, legal, financial| ExcellentRequired
    Critical -->|No| Budget
    
    Budget -->|Limited| Latency
    Budget -->|Flexible| GoodAcceptable
    
    Latency -->|Very high priority| FairAcceptable
    Latency -->|Moderate| GoodAcceptable
    
    FairAcceptable -.->|WER &gt; 10%| Reconsider
```

### Application-Specific Guidance

| Application Type | Recommended Tier | Rationale |
|-----------------|------------------|-----------|
| Medical dictation | Excellent (< 3%) | Errors can impact patient safety |
| Customer service | Good (3-5%) | Occasional errors tolerable with confirmation |
| Voice search | Good (3-5%) | Search algorithms handle minor variations |
| Voice assistants | Good-Excellent | Balance of speed and accuracy needed |
| Internal tools | Fair (5-10%) | Cost/speed may outweigh perfect accuracy |
| Real-time translation | Excellent (< 3%) | Errors compound in translation |

### Trade-off Analysis

The Pareto frontier plots in [README.md:22-34]() visualize the latency/accuracy trade-off:
- Services on the frontier are optimal for their tier
- Moving to a better tier often increases latency
- P95 latency is the critical constraint for voice agents

**Sources:** [README.md:22-50](), [docs/analysis.md:238-264]()

---

## Mean WER vs Pooled WER

### Metric Comparison

The system reports two WER aggregations with different characteristics:

| Metric | Calculation | Best For |
|--------|-------------|----------|
| **WER Mean** | Average of per-sample WER | Identifying outlier samples |
| **Pooled WER** | Total errors / Total reference words | Overall service quality |

### When They Differ

From [docs/analysis.md:260-263]():
- **High Mean, Low Pooled**: A few very bad samples skew the average
- **Similar Values**: Consistent error rates across sample lengths
- **Low Mean, High Pooled**: Errors concentrated in longer utterances

### Example Interpretation

From [README.md:9-20]():
```
| Service | Perfect | WER Mean | Pooled WER |
|---------|---------|----------|------------|
| azure   | 82.9%   | 1.21%    | 1.18%      |  ← Consistent (Excellent)
| cartesia| 60.5%   | 3.92%    | 4.36%      |  ← More errors on long samples
```

**Recommendation**: Use **Pooled WER** for tier classification as it weights errors by reference length and is more stable with small sample sizes.

**Sources:** [README.md:9-20](), [docs/analysis.md:260-263]()

---

## Relationship to Perfect Transcription Rate

### Perfect Rate Correlation

The "Perfect" percentage in reports indicates samples with 0% WER. This metric correlates with quality tiers:

| Tier | Typical Perfect Rate | Interpretation |
|------|---------------------|----------------|
| Excellent (< 3%) | 75-85% | Most samples transcribed perfectly |
| Good (3-5%) | 65-80% | Majority of samples are perfect |
| Fair (5-10%) | 50-70% | Significant perfect samples, but notable errors |
| Poor (> 10%) | < 60% | Less than majority are perfect |

### Example from Benchmark Results

From [README.md:11-19]():
```
| Service    | Perfect | Pooled WER | Tier      |
|------------|---------|------------|-----------|
| azure      | 82.9%   | 1.18%      | Excellent |
| openai     | 75.9%   | 3.06%      | Good      |
| cartesia   | 60.5%   | 4.36%      | Good      |
```

A high perfect rate (> 80%) strongly indicates excellent-tier performance, but pooled WER remains the definitive metric.

**Sources:** [README.md:9-20]()

---

## Technical Implementation Details

### Quality Tier Usage in Code

While the tier thresholds are documented, the codebase does not explicitly implement tier classification. The thresholds exist in documentation for user interpretation:

- [README.md:249-257]() - Tier definitions in documentation
- [docs/analysis.md:249-257]() - Tier interpretation guidance

### Potential Enhancement

The tier framework could be implemented as a utility function:

```python
# Hypothetical implementation (not in current codebase)
def classify_wer_tier(wer_percentage: float) -> str:
    """Classify WER percentage into quality tier."""
    if wer_percentage < 3.0:
        return "Excellent"
    elif wer_percentage < 5.0:
        return "Good"
    elif wer_percentage < 10.0:
        return "Fair"
    else:
        return "Poor"
```

This function does not currently exist but represents how tiers could be programmatically assigned.

### Database Queries for Tier Analysis

Users can query the database to count services by tier:

```sql
-- Count services by quality tier
SELECT 
    CASE 
        WHEN pooled_wer < 3.0 THEN 'Excellent'
        WHEN pooled_wer < 5.0 THEN 'Good'
        WHEN pooled_wer < 10.0 THEN 'Fair'
        ELSE 'Poor'
    END as tier,
    COUNT(*) as service_count
FROM (
    SELECT 
        service_name,
        SUM(substitutions + deletions + insertions) * 100.0 / SUM(reference_words) as pooled_wer
    FROM wer_metrics
    GROUP BY service_name
)
GROUP BY tier;
```

**Sources:** [README.md:249-257](), [docs/analysis.md:307-343]()

---

## Summary

Quality tiers provide a standardized framework for interpreting WER metrics:

- **Excellent (< 3%)**: Production-ready for critical applications
- **Good (3-5%)**: Suitable for most voice agent deployments
- **Fair (5-10%)**: Acceptable for non-critical use cases
- **Poor (> 10%)**: Generally not recommended for production

Use **Pooled WER** as the primary metric for tier classification. Consider the trade-off between accuracy and latency (TTFS) when choosing services, as visualized in Pareto frontier plots. The tier framework helps translate raw WER percentages into actionable guidance for service selection.

**Sources:** [README.md:1-259](), [docs/analysis.md:1-397]()

---

# Page: Workflows & Best Practices

# Workflows & Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



This page describes common workflows for benchmarking STT services and best practices for achieving reliable, reproducible results. It covers the complete end-to-end workflow, ground truth quality assurance, database isolation strategies, and techniques for updating and re-running benchmarks.

For installation and initial setup, see [Getting Started](#2). For detailed command syntax, see [CLI Commands Reference](#3). For understanding report outputs, see [Analysis & Visualization](#7).

---

## Complete Benchmarking Workflow

The standard production workflow follows a five-phase sequence: download audio samples, run STT benchmarks, generate ground truth, calculate semantic WER, and analyze results.

### Workflow Diagram

```mermaid
graph TB
    Start["Start: New Benchmark"] --> Download
    
    Download["Phase 1: Download Samples<br/>stt-benchmark download"] --> DownloadCheck{Samples<br/>downloaded?}
    DownloadCheck -->|No| Download
    DownloadCheck -->|Yes| Run
    
    Run["Phase 2: Run Benchmarks<br/>stt-benchmark run"] --> RunCheck{All services<br/>complete?}
    RunCheck -->|Errors| RunDebug["Check error logs<br/>Re-run failed services"]
    RunDebug --> Run
    RunCheck -->|Yes| GroundTruth
    
    GroundTruth["Phase 3: Generate Ground Truth<br/>stt-benchmark ground-truth iterate"] --> GTCheck{Quality<br/>review needed?}
    GTCheck -->|Yes| Review["Human Review<br/>stt-benchmark ground-truth review"]
    GTCheck -->|No| Import
    Review --> Import["Import Ground Truth<br/>stt-benchmark ground-truth import"]
    Import --> WER
    
    WER["Phase 4: Calculate WER<br/>stt-benchmark wer"] --> WERCheck{WER<br/>complete?}
    WERCheck -->|Errors| WERDebug["Check ground truth<br/>coverage"]
    WERDebug --> WER
    WERCheck -->|Yes| Report
    
    Report["Phase 5: Analyze Results<br/>stt-benchmark report"] --> Decision{Need<br/>corrections?}
    Decision -->|Ground truth errors| GTEdit["Fix ground truth<br/>ground-truth edit"]
    GTEdit --> WERRecalc["Recalculate WER<br/>wer --force-recalculate"]
    WERRecalc --> Report
    Decision -->|Re-run services| RunAgain["run --no-skip-existing"]
    RunAgain --> WER
    Decision -->|Done| End["Export/Share Results"]
    
    style Download fill:#e1f5ff
    style Run fill:#ffe1e1
    style GroundTruth fill:#fff4e1
    style WER fill:#f0e1ff
    style Report fill:#e1ffe1
```

**Sources:** [docs/analysis.md:1-397](), [docs/cli.md:580-642](), [README.md:56-76]()

### Phase 1: Download Audio Samples

Download samples from the HuggingFace dataset using `DatasetDownloader`:

```bash
# Download 1000 samples for comprehensive benchmark
uv run stt-benchmark download --num-samples 1000

# Apply duration filters for specific use cases
uv run stt-benchmark download --num-samples 500 \
  --min-duration 5 --max-duration 15
```

**Storage:** Audio files are saved to `stt_benchmark_data/audio/` as 16kHz PCM WAV files. Sample metadata (including `dataset_index`, `duration_seconds`, `audio_path`) is stored in the `samples` table of `results.db`.

**Best Practice:** Download all samples upfront before running benchmarks. Incremental downloads using `--offset` can cause sample ID mismatches if the dataset order changes.

**Sources:** [docs/analysis.md:33-50](), [docs/cli.md:24-53](), [README.md:203-210]()

### Phase 2: Run STT Benchmarks

Execute benchmarks using `BenchmarkRunner` to measure TTFS and collect transcriptions:

```bash
# Benchmark multiple services
uv run stt-benchmark run --services deepgram,openai,assemblyai

# Benchmark all configured services
uv run stt-benchmark run --services all

# Limit to subset for testing
uv run stt-benchmark run --services deepgram --limit 100
```

**What's Measured:**
- **TTFS (Time To Final Segment):** Measured from `VADUserStoppedSpeakingFrame` (minus `stop_secs`) to final `TranscriptionFrame` receipt
- **Transcription:** Full text output stored for WER calculation
- **Errors:** Service failures, timeouts, or connection issues

**Results Storage:** The `BenchmarkRunner` stores results in `benchmark_results` table with fields: `sample_id`, `service_name`, `ttfb_seconds`, `transcription`, `error`.

**Re-running:** By default, `--skip-existing` is enabled, so re-running will only process samples without existing results. Use `--no-skip-existing` to force re-execution.

**Sources:** [docs/analysis.md:52-103](), [docs/cli.md:57-111](), [README.md:98-127]()

### Phase 3: Generate and Review Ground Truth

Ground truth transcriptions serve as reference for WER calculation. The `GeminiTranscriber` class generates initial transcriptions, which can then be reviewed and corrected.

```bash
# Generate iteration for review (saves to JSONL)
uv run stt-benchmark ground-truth iterate --samples 1000

# List available runs
uv run stt-benchmark ground-truth list

# Review with audio playback
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00

# Import to database (auto-detects _notes.jsonl corrections)
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl
```

**File Structure:**
```
stt_benchmark_data/ground_truth_runs/
├── 2026-01-20_14-30-00.jsonl        # AI transcriptions
└── 2026-01-20_14-30-00_notes.jsonl  # Human corrections
```

**Import Behavior:** The `import` command automatically merges corrections from `_notes.jsonl` if present. Corrected samples are stored in `ground_truths` table with `verified_by='human'`.

See [Ground Truth Quality Assurance](#ground-truth-quality-assurance) below for detailed QA workflow.

**Sources:** [docs/analysis.md:105-236](), [docs/cli.md:114-221](), [README.md:166-174]()

### Phase 4: Calculate Semantic WER

Use `SemanticWERCalculator` with Claude to evaluate transcription accuracy:

```bash
# Calculate for all services with benchmark results
uv run stt-benchmark wer

# Calculate for specific services
uv run stt-benchmark wer --services deepgram,openai

# Force recalculate if ground truth updated
uv run stt-benchmark wer --force-recalculate
```

**What Happens:**
1. `SemanticWERCalculator` loads ground truth from `ground_truths` table
2. Loads STT transcriptions from `benchmark_results` table
3. Normalizes both texts using `normalize_text()`
4. Calls Claude API with semantic comparison prompt
5. Stores results in `wer_metrics` table and reasoning traces in `semantic_wer_traces` table

**Skip Logic:** By default, WER is only calculated for sample/service pairs without existing entries in `wer_metrics`. Use `--force-recalculate` to delete and recalculate all metrics.

**Sources:** [docs/analysis.md:125-153](), [docs/cli.md:319-367](), [README.md:129-143]()

### Phase 5: Analyze Results

Generate comparison tables and detailed reports using `Statistics` engine:

```bash
# Compare all services
uv run stt-benchmark report

# Detailed report for single service
uv run stt-benchmark report --service deepgram

# Show worst 10 samples
uv run stt-benchmark report --service deepgram --errors 10
```

**Output Files (for `--service` reports):**
- `stt_benchmark_data/validation_summary.txt` - Statistics, percentiles, outliers
- `stt_benchmark_data/validation_full.csv` - Per-sample data

**Key Metrics:**
- **Pooled WER:** Total errors / total reference words (more stable than mean)
- **TTFS P95/P99:** Critical for production voice agents
- **Perfect %:** Percentage of samples with 0% WER

**Sources:** [docs/analysis.md:156-198](), [docs/cli.md:369-423](), [README.md:186-198]()

---

## Ground Truth Quality Assurance

High-quality ground truth is essential for accurate WER calculation. The system supports two workflows: quick direct import for initial benchmarks, and iterative review for production-quality results.

### Ground Truth QA Workflow

```mermaid
stateDiagram-v2
    [*] --> GenerateIteration: ground-truth iterate
    
    state "Generate AI Transcriptions" as GenerateIteration {
        [*] --> GeminiTranscriber
        GeminiTranscriber --> SaveJSONL: Save to timestamped JSONL
    }
    
    SaveJSONL --> ListRuns: ground-truth list
    ListRuns --> ReviewSession: ground-truth review <run_id>
    
    state "Interactive Review Session" as ReviewSession {
        [*] --> LoadProgress: Load existing reviews/<br/>edits from _notes.jsonl
        LoadProgress --> DisplaySample: Show next unreviewed sample
        
        DisplaySample --> WaitInput: Display transcription<br/>Wait for user input
        
        state "User Actions" as WaitInput {
            PlayAudio[p]: Play audio with ffplay
            EditText[e]: Edit transcription
            Approve[a]: Mark as correct
            AddNote[n]: Flag for later review
            Skip[Enter]: Skip to next
            Quit[q]: Save and exit
        }
        
        PlayAudio --> WaitInput: Audio plays
        EditText --> SaveEdit: Save to _notes.jsonl
        Approve --> SaveApproval: Save to _notes.jsonl
        AddNote --> SaveNote: Save to _notes.jsonl
        Skip --> NextSample
        
        SaveEdit --> NextSample
        SaveApproval --> NextSample
        SaveNote --> NextSample
        
        NextSample --> DisplaySample: More samples
        NextSample --> [*]: All reviewed or quit
        Quit --> [*]: Progress saved
    }
    
    ReviewSession --> MoreReview{Need more<br/>review?}
    MoreReview -->|Yes| ReviewSession: Resume from<br/>saved progress
    MoreReview -->|No| ImportCmd: ground-truth import <file>
    
    state "Import with Corrections" as ImportCmd {
        [*] --> LoadJSONL: Load main JSONL
        LoadJSONL --> DetectNotes: Auto-detect<br/>_notes.jsonl
        DetectNotes --> MergeCorrections: Merge human edits
        MergeCorrections --> SaveDB: Update ground_truths table
        SaveDB --> [*]: Import complete
    }
    
    ImportCmd --> DBUpdated[(ground_truths table<br/>with verified_by='human')]
    DBUpdated --> WERCalc: wer command
    WERCalc --> [*]
    
    state "Quick Fix Path" as QuickFix {
        DBUpdated --> EditCmd: ground-truth edit <sample_id>
        EditCmd --> DirectUpdate: Update specific sample
        DirectUpdate --> DBUpdated: Updated
    }
```

**Sources:** [docs/cli.md:114-316](), [docs/analysis.md:199-236]()

### Review Session Best Practices

**Batch Review Pattern:**
Review sessions can be interrupted and resumed. Progress is automatically saved to `_notes.jsonl`:

```bash
# Session 1: Review 50 samples, then press 'q'
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00
# ... review 50, quit ...

# Session 2: Automatically resumes from sample 51
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00
# Output: "Found 50 existing reviews, starting from sample 51"
```

**Review Controls:**

| Key | Action | Saves to _notes.jsonl? |
|-----|--------|------------------------|
| `p` / `r` | Play/replay audio | No |
| `e` | Edit transcription | Yes - with corrected text |
| `a` | Approve transcription | Yes - marks as verified |
| `n` | Add note/flag | Yes - with note text |
| `Enter` | Skip | No |
| `q` | Quit | Saves session progress |

**What Gets Saved:**
The `_notes.jsonl` file stores all user actions with metadata:

```json
{
  "sample_id": "abc123",
  "action": "edit",
  "corrected_text": "Resume playing",
  "original_text": "Resume plane",
  "timestamp": "2026-01-20T14:35:12",
  "reviewer": "system"
}
```

**Sources:** [docs/cli.md:243-289](), [docs/analysis.md:206-236]()

### Import and Post-Import Corrections

**Import Behavior:**
The `import` command processes both the main JSONL and `_notes.jsonl`:

```bash
# Import merges corrections automatically
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl

# Output:
# Found 42 human corrections in notes file
# ✓ Imported 1000 ground truth transcriptions
#   (42 with human corrections)
```

**Database Storage:**
Imported entries in `ground_truths` table include:
- `ground_truth_text`: The corrected transcription (or original if not edited)
- `gemini_transcription`: Original AI transcription (preserved)
- `verified_by`: `'human'` if reviewed, `'ai'` if not
- `verification_timestamp`: When the review occurred

**Post-Import Quick Fixes:**
Use `ground-truth edit` for fixing individual samples after import:

```bash
# Edit specific sample (prompts for new text)
uv run stt-benchmark ground-truth edit f3464b75

# Or provide text directly
uv run stt-benchmark ground-truth edit f3464b75 \
  --text "Resume playing"
```

**Force Re-Import:**
After additional review sessions on the same run:

```bash
# Re-import with --force to update existing entries
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl \
  --force
```

**Sources:** [docs/cli.md:172-221](), [docs/cli.md:631-641]()

### Code Components for Ground Truth

```mermaid
graph LR
    subgraph "CLI Layer"
        IterateCmd["stt_benchmark.cli.ground_truth<br/>iterate_command()"]
        ReviewCmd["stt_benchmark.cli.ground_truth<br/>review_command()"]
        ImportCmd["stt_benchmark.cli.ground_truth<br/>import_command()"]
        EditCmd["stt_benchmark.cli.ground_truth<br/>edit_command()"]
    end
    
    subgraph "Core Components"
        GeminiTranscriber["stt_benchmark.transcription<br/>GeminiTranscriber"]
        ReviewManager["stt_benchmark.review<br/>GroundTruthReview"]
        ImportManager["stt_benchmark.review<br/>import_ground_truth_from_jsonl()"]
    end
    
    subgraph "Storage Layer"
        DBManager["stt_benchmark.storage<br/>DatabaseManager"]
        GTTable[("ground_truths table<br/>in results.db")]
    end
    
    subgraph "File System"
        JSONL["stt_benchmark_data/<br/>ground_truth_runs/<br/><timestamp>.jsonl"]
        Notes["stt_benchmark_data/<br/>ground_truth_runs/<br/><timestamp>_notes.jsonl"]
    end
    
    IterateCmd --> GeminiTranscriber
    GeminiTranscriber --> JSONL
    
    ReviewCmd --> ReviewManager
    ReviewManager --> JSONL
    ReviewManager --> Notes
    
    ImportCmd --> ImportManager
    ImportManager --> JSONL
    ImportManager --> Notes
    ImportManager --> DBManager
    DBManager --> GTTable
    
    EditCmd --> DBManager
```

**Sources:** [stt_benchmark/cli/ground_truth.py](), [stt_benchmark/transcription/gemini_transcriber.py](), [stt_benchmark/review/]()

---

## Test vs Production Databases

The system uses two separate SQLite databases to enable safe experimentation without affecting production benchmarks.

### Database Isolation Architecture

```mermaid
graph TB
    subgraph "CLI Commands with --test Flag"
        RunTest["run --test"]
        WERTest["wer --test"]
        ReportTest["report --test"]
        ImportTest["ground-truth import --test"]
        ExportTest["export --test"]
    end
    
    subgraph "CLI Commands (Default)"
        Run["run"]
        WER["wer"]
        Report["report"]
        Import["ground-truth import"]
        Export["export"]
    end
    
    subgraph "Production Database"
        ProdDB[("results.db")]
        ProdSamples["samples"]
        ProdBenchmark["benchmark_results"]
        ProdGT["ground_truths"]
        ProdWER["wer_metrics"]
        
        ProdDB --> ProdSamples
        ProdDB --> ProdBenchmark
        ProdDB --> ProdGT
        ProdDB --> ProdWER
    end
    
    subgraph "Test Database"
        TestDB[("test_results.db")]
        TestSamples["samples<br/>(auto-copied)"]
        TestBenchmark["benchmark_results"]
        TestGT["ground_truths<br/>(must import)"]
        TestWER["wer_metrics"]
        
        TestDB --> TestSamples
        TestDB --> TestBenchmark
        TestDB --> TestGT
        TestDB --> TestWER
    end
    
    subgraph "Shared Resources"
        AudioFiles["stt_benchmark_data/audio/<br/>PCM WAV files"]
        GTRuns["stt_benchmark_data/ground_truth_runs/<br/>JSONL files"]
    end
    
    Run --> ProdDB
    WER --> ProdDB
    Report --> ProdDB
    Import --> ProdDB
    Export --> ProdDB
    
    RunTest --> TestDB
    WERTest --> TestDB
    ReportTest --> TestDB
    ImportTest --> TestDB
    ExportTest --> TestDB
    
    ProdSamples -.->|References| AudioFiles
    TestSamples -.->|References| AudioFiles
    
    ProdDB -.->|One-time auto-copy| TestSamples
    GTRuns -.->|Manual import| ProdGT
    GTRuns -.->|Manual import| TestGT
    
    style ProdDB fill:#ffe1e1
    style TestDB fill:#e1f5ff
    style AudioFiles fill:#fff4e1
```

**Sources:** [docs/cli.md:518-577](), [README.md:203-221]()

### When to Use Test Database

**Quick Service Validation:**
```bash
# Test all configured services with 1 sample each
uv run stt-benchmark run --test --limit 1 --no-skip-existing

# View basic results (transcription only, no WER)
uv run stt-benchmark report --test
```

**Full Test Workflow with WER:**
```bash
# 1. Run test benchmarks
uv run stt-benchmark run --test --services deepgram,assemblyai --limit 100

# 2. Import ground truth to test database
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl \
  --test

# 3. Calculate WER on test data
uv run stt-benchmark wer --test

# 4. View full results with WER
uv run stt-benchmark report --test

# 5. Clean up when done
rm stt_benchmark_data/test_results.db
```

**Use Cases for Test Database:**
- Testing new service configurations before production runs
- Verifying API keys and endpoints work correctly
- Testing changes to service factory functions in `services.py`
- Validating Pipecat version upgrades
- Experimenting with different VAD `stop_secs` values
- Running CI/CD integration tests

**Critical Note:** Ground truth must be imported separately to each database. The test database does NOT share ground truth with production. If you run `wer --test` without importing ground truth to the test database, WER calculation will fail with "no ground truth" errors.

**Sources:** [docs/cli.md:532-577](), [docs/cli.md:74]()

### Database Code Implementation

```mermaid
graph TB
    subgraph "Database Abstraction"
        GetDB["get_database_manager()<br/>in storage/__init__.py"]
        DBFactory["DatabaseManager factory"]
    end
    
    subgraph "Decision Logic"
        CheckTest{--test flag<br/>provided?}
    end
    
    subgraph "Database Instances"
        ProdDBM["DatabaseManager<br/>db_path='results.db'"]
        TestDBM["DatabaseManager<br/>db_path='test_results.db'"]
    end
    
    GetDB --> CheckTest
    CheckTest -->|No| ProdDBM
    CheckTest -->|Yes| TestDBM
    
    ProdDBM --> ProdOps["CRUD operations on<br/>production database"]
    TestDBM --> TestOps["CRUD operations on<br/>test database"]
    
    TestDBM -.->|First access| AutoCopy["Auto-copy samples<br/>from results.db if exists"]
```

**Key Implementation Details:**
- `get_database_manager(test_mode: bool)` returns appropriate `DatabaseManager` instance
- Test database auto-copies `samples` table from production on first use
- All other tables start empty in test database
- Both databases use identical schema defined in `DatabaseManager.create_tables()`

**Sources:** [stt_benchmark/storage/__init__.py](), [stt_benchmark/storage/database.py]()

---

## Re-running & Updating

The system supports multiple re-run scenarios: adding new services, updating ground truth, fixing errors, and force recalculation.

### Re-run Decision Matrix

| Scenario | Command | Key Flag | Notes |
|----------|---------|----------|-------|
| Add new service | `run --services newservice` | `--skip-existing` (default) | Only processes new service |
| Re-benchmark service | `run --services service` | `--no-skip-existing` | Overwrites existing results |
| Fix failed samples | `run --services service` | `--skip-existing` (default) | Only processes samples with errors |
| Update ground truth | `ground-truth edit` or `import --force` | `--force` for import | Updates `ground_truths` table |
| Recalculate WER | `wer` | `--force-recalculate` | Deletes and recalcs `wer_metrics` |
| Test configuration | `run --test` | `--test` | Uses `test_results.db` |

**Sources:** [docs/analysis.md:88-103](), [docs/cli.md:616-641]()

### Adding New Services to Existing Benchmark

```bash
# Already have results for deepgram, openai
# Now add assemblyai

uv run stt-benchmark run --services assemblyai
# Only runs assemblyai (skip-existing is default)

# Calculate WER for new service
uv run stt-benchmark wer --services assemblyai

# View updated comparison
uv run stt-benchmark report
```

**Behavior:** `--skip-existing` checks `benchmark_results` table for existing `(sample_id, service_name)` pairs. New services are automatically processed.

**Sources:** [docs/cli.md:72](), [docs/analysis.md:96-101]()

### Updating Ground Truth and Recalculating WER

**Scenario 1: Found errors in imported ground truth**

```bash
# Option A: Edit individual samples
uv run stt-benchmark ground-truth edit f3464b75 \
  --text "Corrected transcription"

# Option B: Re-review and re-import
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00
# Make corrections...
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl \
  --force

# Recalculate WER with updated ground truth
uv run stt-benchmark wer --force-recalculate

# View updated results
uv run stt-benchmark report
```

**Scenario 2: Want to use different ground truth source**

```bash
# Import new ground truth (overwrites existing)
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-22_10-00-00.jsonl \
  --force

# Force WER recalculation
uv run stt-benchmark wer --force-recalculate
```

**WER Recalculation Behavior:**
- Without `--force-recalculate`: Only calculates missing `(sample_id, service_name)` pairs in `wer_metrics`
- With `--force-recalculate`: Deletes all matching rows in `wer_metrics` and `semantic_wer_traces`, then recalculates

**Sources:** [docs/cli.md:616-641](), [docs/analysis.md:230-234]()

### Re-running Failed Benchmarks

**Check for errors:**
```bash
# View services with errors
uv run stt-benchmark report

# Query database directly
sqlite3 stt_benchmark_data/results.db \
  "SELECT service_name, COUNT(*) FROM benchmark_results 
   WHERE error IS NOT NULL 
   GROUP BY service_name;"
```

**Re-run failed samples:**
```bash
# Delete failed samples for specific service
sqlite3 stt_benchmark_data/results.db \
  "DELETE FROM benchmark_results 
   WHERE service_name='deepgram' AND error IS NOT NULL;"

# Re-run (will only process deleted samples due to skip-existing)
uv run stt-benchmark run --services deepgram
```

**Sources:** [docs/analysis.md:88-103]()

### Force Re-execution

**Complete re-benchmark of a service:**
```bash
# Delete all existing results for service
sqlite3 stt_benchmark_data/results.db \
  "DELETE FROM benchmark_results WHERE service_name='deepgram';"
sqlite3 stt_benchmark_data/results.db \
  "DELETE FROM wer_metrics WHERE service_name='deepgram';"

# Re-run benchmarks
uv run stt-benchmark run --services deepgram

# Recalculate WER
uv run stt-benchmark wer --services deepgram
```

**Alternative: Use --no-skip-existing**
```bash
# Overwrite all existing results
uv run stt-benchmark run --services deepgram --no-skip-existing
```

**Warning:** This re-runs ALL samples, even successful ones. Use database deletion for selective re-runs.

**Sources:** [docs/cli.md:99-103]()

---

## Best Practices by Phase

### Download Phase

**Sample Size Selection:**
- **Quick validation:** 50-100 samples
- **Service comparison:** 500+ samples
- **Production benchmarks:** 1000+ samples
- **Statistical significance:** Ensure at least 100 samples per service

**Duration Filtering:**
```bash
# Voice agent typical range (5-15 seconds)
uv run stt-benchmark download --num-samples 1000 \
  --min-duration 5 --max-duration 15
```

**Incremental Downloads:**
Avoid using `--offset` unless necessary. Dataset order may change between downloads, causing sample ID mismatches.

**Sources:** [docs/analysis.md:33-50](), [docs/cli.md:24-53]()

### Run Phase

**Service Selection:**
```bash
# Start with 2-3 services for baseline
uv run stt-benchmark run --services deepgram,openai

# Add more services incrementally
uv run stt-benchmark run --services assemblyai,azure,aws
```

**VAD Tuning:**
The `--vad-stop-secs` parameter controls speech end detection:
- **Default (0.2s):** Balanced - works for most cases
- **Shorter (0.1s):** Faster TTFS, risk of cutting off speech
- **Longer (0.3s):** More accurate end detection, slower TTFS

```bash
# Conservative setting for unclear audio
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.3
```

**Error Handling:**
Monitor errors during run and investigate patterns:
```bash
# Check error distribution
sqlite3 stt_benchmark_data/results.db \
  "SELECT service_name, error, COUNT(*) 
   FROM benchmark_results 
   WHERE error IS NOT NULL 
   GROUP BY service_name, error;"
```

**Sources:** [docs/cli.md:57-111](), [README.md:98-127]()

### Ground Truth Phase

**Quick vs Quality Workflows:**

| Approach | Command | Use Case | Quality |
|----------|---------|----------|---------|
| Direct | `ground-truth` (no subcommand) | Quick benchmarks, internal testing | AI-only |
| Iterative | `iterate` → `review` → `import` | Production benchmarks, public results | Human-verified |

**Review Strategy:**
- Review in batches of 50-100 samples per session
- Focus on samples with high WER across multiple services
- Use `--errors` flag to identify problematic samples:
```bash
uv run stt-benchmark report --service deepgram --errors 20
# Review these sample_ids in ground truth
```

**Audio Playback Requirement:**
Install `ffmpeg` for audio playback in review sessions:
```bash
# macOS
brew install ffmpeg

# Ubuntu
sudo apt-get install ffmpeg
```

**Sources:** [docs/analysis.md:199-236](), [docs/cli.md:243-289]()

### WER Phase

**Coverage Verification:**
Before running WER, ensure ground truth coverage:
```bash
sqlite3 stt_benchmark_data/results.db \
  "SELECT COUNT(DISTINCT sample_id) FROM ground_truths;"
  
sqlite3 stt_benchmark_data/results.db \
  "SELECT COUNT(DISTINCT sample_id) FROM samples;"
```

**Selective WER Calculation:**
```bash
# Only calculate for services you've benchmarked
uv run stt-benchmark wer --services deepgram,openai

# Skip already calculated (default behavior)
uv run stt-benchmark wer
```

**Debugging WER Issues:**
View Claude's semantic reasoning for specific samples:
```bash
sqlite3 stt_benchmark_data/results.db \
  "SELECT sample_id, service_name, semantic_trace 
   FROM semantic_wer_traces 
   WHERE sample_id='abc123' AND service_name='deepgram';"
```

**Sources:** [docs/cli.md:319-367](), [docs/analysis.md:125-153]()

### Report Phase

**Comparison Table Best Practices:**
- Always review the comparison table first to identify outliers
- Check `Transcripts` percentage - low values indicate service issues
- Compare `Pooled WER` (more stable) vs `WER Mean` (more volatile)
- P95/P99 TTFS are more important than median for production

**Detailed Analysis:**
```bash
# Generate detailed report
uv run stt-benchmark report --service deepgram

# Review validation_summary.txt for:
# - Duration-based breakdowns
# - Outlier samples
# - Percentile distributions

# Review validation_full.csv for:
# - Per-sample analysis
# - Correlation between duration and WER
# - Specific problem samples
```

**Identifying Issues:**
```bash
# Find worst samples across all services
uv run stt-benchmark report --service deepgram --errors 10
uv run stt-benchmark report --service openai --errors 10

# If same samples fail across services: audio quality issue
# If different samples fail: service-specific issue
```

**Sources:** [docs/analysis.md:156-198](), [docs/cli.md:369-423]()

### Export Phase

**When to Export:**
- Sharing results with STT providers for verification
- Publishing benchmark results
- Archiving completed benchmarks
- Enabling third-party WER recalculation

**Export Best Practices:**
```bash
# Export with all formats (CSV + JSON + README)
uv run stt-benchmark export --service deepgram

# Export to organized directory structure
uv run stt-benchmark export --service deepgram \
  --output ./benchmarks/deepgram_2026-01-20

# Export includes:
# - Full benchmark results
# - Ground truth
# - Normalized texts
# - WER metrics
# - Instructions for verification
```

**Sources:** [docs/cli.md:425-500]()

---

## Common Workflow Patterns

### Pattern 1: Quick Service Test

```bash
# 1. Test with 10 samples in test database
uv run stt-benchmark run --test --services newservice --limit 10

# 2. View transcriptions
uv run stt-benchmark report --test

# 3. If looks good, run on main database
uv run stt-benchmark run --services newservice --limit 100

# 4. Calculate WER (requires existing ground truth)
uv run stt-benchmark wer --services newservice

# 5. Compare to other services
uv run stt-benchmark report
```

### Pattern 2: Production Benchmark

```bash
# 1. Download comprehensive dataset
uv run stt-benchmark download --num-samples 1000

# 2. Run all services
uv run stt-benchmark run --services all

# 3. Generate ground truth with iterative review
uv run stt-benchmark ground-truth iterate --samples 1000
uv run stt-benchmark ground-truth review <run_id>
# (Review in batches, can quit and resume)

# 4. Import with corrections
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/<run_id>.jsonl

# 5. Calculate WER
uv run stt-benchmark wer

# 6. Analyze and export
uv run stt-benchmark report
uv run stt-benchmark report --service deepgram
uv run stt-benchmark export --service deepgram
```

### Pattern 3: Iterative Refinement

```bash
# 1. Run initial benchmark
uv run stt-benchmark run --services deepgram --limit 200

# 2. Quick ground truth (no review)
uv run stt-benchmark ground-truth --limit 200

# 3. Calculate initial WER
uv run stt-benchmark wer --services deepgram

# 4. Find worst samples
uv run stt-benchmark report --service deepgram --errors 20

# 5. Review and fix ground truth for worst samples
uv run stt-benchmark ground-truth edit <sample_id_1> --text "..."
uv run stt-benchmark ground-truth edit <sample_id_2> --text "..."

# 6. Recalculate WER
uv run stt-benchmark wer --services deepgram --force-recalculate

# 7. Repeat until WER stabilizes
```

**Sources:** [docs/analysis.md:366-397](), [docs/cli.md:580-614]()

---

## Troubleshooting Common Issues

### "No ground truth for sample X"

**Cause:** WER calculation requires ground truth, but sample X has no entry in `ground_truths` table.

**Solution:**
```bash
# Check ground truth coverage
sqlite3 stt_benchmark_data/results.db \
  "SELECT COUNT(*) FROM ground_truths;"

# Generate missing ground truth
uv run stt-benchmark ground-truth

# For test database, must import separately
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/<run_id>.jsonl \
  --test
```

### Test Database Shows No WER

**Cause:** Ground truth not imported to test database.

**Solution:**
```bash
# Test database needs separate ground truth import
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/<run_id>.jsonl \
  --test

# Then calculate WER
uv run stt-benchmark wer --test
```

### High Error Rate on Specific Service

**Diagnosis:**
```bash
# Check error messages
sqlite3 stt_benchmark_data/results.db \
  "SELECT sample_id, error FROM benchmark_results 
   WHERE service_name='service' AND error IS NOT NULL 
   LIMIT 10;"

# Common causes:
# - API key issues: Check .env file
# - Rate limiting: Wait and re-run
# - Timeout: Adjust timeout or check audio files
# - Model not available: Check service configuration
```

### WER Seems Incorrect

**Diagnosis:**
```bash
# View Claude's reasoning for specific sample
sqlite3 stt_benchmark_data/results.db \
  "SELECT semantic_trace FROM semantic_wer_traces 
   WHERE sample_id='<id>' AND service_name='<service>';" | less

# Common causes:
# - Ground truth error: Review and correct
# - Normalization issue: Check normalized_reference vs normalized_hypothesis
# - LLM evaluation variance: Semantic WER has ~1-2% variance
```

**Sources:** [docs/analysis.md:266-302]()

---

# Page: Complete Benchmarking Workflow

# Complete Benchmarking Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



This page describes the end-to-end workflow for benchmarking STT services, from downloading audio samples to generating reports with latency and accuracy metrics. This is the standard production workflow using the main database.

For information about using the test database for safe experimentation, see [Test vs Production Databases](#6.3). For ground truth quality assurance workflows, see [Ground Truth Quality Assurance](#6.2). For re-running benchmarks and updating results, see [Re-running & Updating](#6.4).

## Workflow Overview

The complete benchmarking workflow consists of five sequential stages, each implemented as a CLI command:

```mermaid
graph TB
    Start["Start: Fresh Benchmark"]
    
    Download["download<br/>Acquire audio samples<br/>from HuggingFace"]
    Run["run<br/>Execute STT benchmarks<br/>Measure TTFS"]
    GroundTruth["ground-truth<br/>Generate reference<br/>transcriptions"]
    WER["wer<br/>Calculate semantic<br/>accuracy metrics"]
    Report["report<br/>Analyze and visualize<br/>results"]
    
    End["End: Complete Results"]
    
    Start --> Download
    Download --> Run
    Run --> GroundTruth
    GroundTruth --> WER
    WER --> Report
    Report --> End
    
    Download -.->|"samples table<br/>results.db"| Run
    Run -.->|"benchmark_results table<br/>results.db"| WER
    GroundTruth -.->|"ground_truths table<br/>results.db"| WER
    WER -.->|"wer_metrics table<br/>results.db"| Report
```

**Sources:** [README.md:58-76](), [docs/analysis.md:1-13]()

Each command is idempotent and can be re-run safely. The system uses SQLite (`results.db`) to track which samples have been processed at each stage, automatically skipping completed work.

---

## Step 1: Download Audio Samples

### Command

```bash
uv run stt-benchmark download --num-samples 1000
```

### What Happens

The `download` command retrieves audio samples from the `pipecat-ai/smart-turn-data-v3.1-train` dataset on HuggingFace. Each sample is:
- Downloaded as 16kHz PCM WAV audio
- Saved to `stt_benchmark_data/audio/{sample_id}.wav`
- Registered in the `samples` table with metadata

**Sources:** [docs/cli.md:24-53](), [README.md:58-63]()

### Data Flow

```mermaid
graph LR
    HF["HuggingFace Dataset<br/>smart-turn-data-v3.1-train"]
    
    Downloader["DatasetDownloader<br/>download_and_save_sample()"]
    
    AudioFiles["stt_benchmark_data/audio/<br/>{sample_id}.wav<br/>16kHz PCM format"]
    
    SamplesTable["samples table<br/>• sample_id (PK)<br/>• dataset_index<br/>• dataset_name<br/>• audio_path<br/>• audio_duration_seconds"]
    
    HF -->|"Streams audio"| Downloader
    Downloader -->|"Saves files"| AudioFiles
    Downloader -->|"INSERT records"| SamplesTable
```

**Sources:** [stt_benchmark/storage/dataset.py](), [stt_benchmark/storage/db.py]()

### Sample Metadata Schema

| Column | Type | Description |
|--------|------|-------------|
| `sample_id` | TEXT PRIMARY KEY | Unique identifier (UUID) |
| `dataset_index` | INTEGER | Index in source dataset |
| `dataset_name` | TEXT | Source dataset name |
| `audio_path` | TEXT | Path to WAV file |
| `audio_duration_seconds` | REAL | Duration of audio |
| `created_at` | TEXT | Download timestamp |

**Sources:** [stt_benchmark/storage/db.py]()

### Recommendations

| Scenario | Sample Count | Rationale |
|----------|--------------|-----------|
| Quick test | 50-100 | Fast iteration, basic validation |
| Development | 200-500 | Meaningful statistics, reasonable runtime |
| Production | 1000+ | High confidence, statistical significance |

**Sources:** [docs/analysis.md:42-44]()

### Verification

```bash
# Check download progress
sqlite3 stt_benchmark_data/results.db "SELECT COUNT(*) FROM samples;"

# Verify audio files
ls -lh stt_benchmark_data/audio/ | head -10
```

**Sources:** [docs/analysis.md:47-49]()

---

## Step 2: Run STT Benchmarks

### Command

```bash
uv run stt-benchmark run --services deepgram,openai,assemblyai
```

### What Happens

The `run` command executes benchmarks for each specified service against each downloaded sample. For each service-sample pair:

1. `PipelineTask` creates a pipeline with `SyntheticInputTransport` and `STTService`
2. Audio is streamed in real-time through `SyntheticInputTransport`
3. `SileroVADAnalyzer` detects speech boundaries
4. STT service processes audio and emits `TranscriptionFrame`s
5. `MetricsCollector` captures TTFS timing
6. `TranscriptionCollector` captures transcription text
7. Results are saved to `benchmark_results` table

**Sources:** [README.md:98-127](), [docs/cli.md:57-110]()

### Execution Pipeline

```mermaid
graph TB
    subgraph "PipelineTask Execution"
        Audio["Audio File<br/>{sample_id}.wav"]
        
        SyntheticInput["SyntheticInputTransport<br/>• Real-time playback<br/>• Silero VAD enabled<br/>• stop_secs=0.2"]
        
        VAD["SileroVADAnalyzer<br/>Emits:<br/>• VADStartedSpeakingFrame<br/>• VADStoppedSpeakingFrame"]
        
        STT["STTService<br/>(from services.py)<br/>Emits:<br/>• TranscriptionFrame<br/>• STTMetricsFrame"]
        
        Metrics["MetricsCollector<br/>Observes:<br/>• VAD stop event<br/>• Final transcript<br/>Calculates: TTFS"]
        
        Transcript["TranscriptionCollector<br/>Accumulates text"]
    end
    
    Results["benchmark_results table<br/>• sample_id, service_name<br/>• ttfb_seconds (TTFS)<br/>• transcription<br/>• error"]
    
    Audio --> SyntheticInput
    SyntheticInput --> VAD
    SyntheticInput --> STT
    VAD --> Metrics
    STT --> Metrics
    STT --> Transcript
    Metrics --> Results
    Transcript --> Results
```

**Sources:** [stt_benchmark/cli/commands/run.py](), [stt_benchmark/benchmarking/observers.py]()

### TTFS Calculation

The Time To Final Segment (TTFS) metric measures perceived latency from the user's perspective:

```
TTFS = final_transcript_time - (vad_stop_time - stop_secs)
```

Where:
- `vad_stop_time` = timestamp of `VADStoppedSpeakingFrame`
- `stop_secs` = VAD silence duration (default 0.2s)
- `final_transcript_time` = timestamp of last `TranscriptionFrame`

**Sources:** [README.md:98-127](), [stt_benchmark/benchmarking/observers.py]()

### Benchmark Results Schema

| Column | Type | Description |
|--------|------|-------------|
| `sample_id` | TEXT | Foreign key to samples |
| `service_name` | TEXT | STT service identifier |
| `model_name` | TEXT | Model configuration |
| `ttfb_seconds` | REAL | TTFS latency measurement |
| `transcription` | TEXT | Full transcription output |
| `error` | TEXT | Error message if failed |
| `created_at` | TEXT | Benchmark timestamp |

**Sources:** [stt_benchmark/storage/db.py]()

### Supported Services

The system supports 20+ STT services through the `pipecat-ai` framework abstraction:

| Service | Factory Function | Configuration |
|---------|------------------|---------------|
| `deepgram` | `create_deepgram_service()` | Requires `DEEPGRAM_API_KEY` |
| `openai` | `create_openai_service()` | Requires `OPENAI_API_KEY` |
| `assemblyai` | `create_assemblyai_service()` | Requires `ASSEMBLYAI_API_KEY` |
| `azure` | `create_azure_service()` | Requires multiple Azure keys |
| `google` | `create_google_service()` | Requires `GOOGLE_API_KEY` |

Full list in [stt_benchmark/services.py]()

**Sources:** [stt_benchmark/services.py](), [README.md:145-149]()

### Monitoring Progress

```bash
# Check benchmark progress
sqlite3 stt_benchmark_data/results.db \
  "SELECT service_name, COUNT(*) as completed 
   FROM benchmark_results 
   GROUP BY service_name;"

# Check for errors
sqlite3 stt_benchmark_data/results.db \
  "SELECT service_name, COUNT(*) as errors 
   FROM benchmark_results 
   WHERE error IS NOT NULL 
   GROUP BY service_name;"
```

**Sources:** [docs/analysis.md:79-94]()

---

## Step 3: Generate Ground Truth

### Command

```bash
uv run stt-benchmark ground-truth
```

### What Happens

The `ground-truth` command generates reference transcriptions using Google Gemini (`gemini-2.0-flash-exp` by default). For each sample without ground truth:

1. `GeminiTranscriber` reads audio file
2. Sends audio to Gemini API with transcription prompt
3. Receives AI-generated transcription
4. Saves to `ground_truths` table with metadata

**Sources:** [README.md:68-69](), [docs/cli.md:114-151]()

### Ground Truth Generation Flow

```mermaid
graph TB
    Samples["samples table<br/>All downloaded samples"]
    
    Filter["Filter samples<br/>WHERE sample_id NOT IN<br/>(SELECT sample_id FROM ground_truths)"]
    
    Gemini["GeminiTranscriber<br/>Uses: google.genai.GenerativeModel<br/>Model: gemini-2.0-flash-exp"]
    
    API["Google Gemini API<br/>Audio → Text transcription"]
    
    GroundTruths["ground_truths table<br/>• sample_id (PK)<br/>• transcription<br/>• source = 'gemini'<br/>• model_name<br/>• verified_by = NULL"]
    
    Samples --> Filter
    Filter --> Gemini
    Gemini --> API
    API --> Gemini
    Gemini --> GroundTruths
```

**Sources:** [stt_benchmark/ground_truth/gemini_transcriber.py](), [stt_benchmark/cli/commands/ground_truth.py]()

### Ground Truth Schema

| Column | Type | Description |
|--------|------|-------------|
| `sample_id` | TEXT PRIMARY KEY | Links to samples table |
| `transcription` | TEXT | Reference transcription text |
| `normalized_text` | TEXT | Normalized for WER calculation |
| `original_text` | TEXT | Original AI text (if corrected) |
| `source` | TEXT | Generation method ('gemini') |
| `model_name` | TEXT | AI model used |
| `verified_by` | TEXT | NULL or 'human' |
| `verified_at` | TEXT | Verification timestamp |

**Sources:** [stt_benchmark/storage/db.py]()

### Alternative: Iterative Workflow

For production-quality benchmarks, use the iterative workflow with human review:

```bash
# Generate iteration (saves to JSONL)
uv run stt-benchmark ground-truth iterate --samples 1000

# Review with audio playback
uv run stt-benchmark ground-truth list
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00

# Import with corrections
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl
```

For details on this workflow, see [Ground Truth Quality Assurance](#6.2).

**Sources:** [docs/cli.md:154-221]()

### Verification

```bash
# Check ground truth coverage
sqlite3 stt_benchmark_data/results.db \
  "SELECT COUNT(*) as with_ground_truth FROM ground_truths;"

# Sample ground truth
sqlite3 stt_benchmark_data/results.db \
  "SELECT sample_id, transcription FROM ground_truths LIMIT 3;"
```

**Sources:** [docs/analysis.md:117-121]()

---

## Step 4: Calculate Semantic WER

### Command

```bash
uv run stt-benchmark wer
```

### What Happens

The `wer` command calculates Word Error Rate using semantic evaluation via Claude. For each benchmark result with ground truth:

1. `SemanticWERCalculator` retrieves ground truth and transcription
2. Both texts are normalized (lowercase, remove punctuation)
3. Normalized texts are sent to Claude 3.5 Sonnet
4. Claude performs semantic comparison and returns error counts
5. WER is calculated: `(substitutions + deletions + insertions) / reference_words`
6. Results saved to `wer_metrics` table
7. Claude's reasoning trace saved to `semantic_wer_traces` table

**Sources:** [README.md:72](), [docs/cli.md:319-366]()

### Semantic WER Calculation Pipeline

```mermaid
graph TB
    subgraph "Input Data"
        BR["benchmark_results table<br/>service transcriptions"]
        GT["ground_truths table<br/>reference transcriptions"]
    end
    
    subgraph "Normalization"
        Norm["normalize_text()<br/>• Lowercase<br/>• Remove punctuation<br/>• Trim whitespace"]
        
        NormRef["normalized_reference<br/>stored in wer_metrics"]
        NormHyp["normalized_hypothesis<br/>stored in wer_metrics"]
    end
    
    subgraph "Claude Evaluation"
        Prompt["SemanticWERCalculator<br/>Claude 3.5 Sonnet prompt:<br/>Compare semantic meaning<br/>Ignore superficial differences"]
        
        Claude["Anthropic Claude API<br/>claude-3-5-sonnet-20241022"]
        
        Response["Claude Response:<br/>• substitutions<br/>• deletions<br/>• insertions<br/>• reasoning trace"]
    end
    
    subgraph "Results Storage"
        WERMetrics["wer_metrics table<br/>• wer = errors / ref_words<br/>• substitutions<br/>• deletions<br/>• insertions<br/>• reference_words"]
        
        Traces["semantic_wer_traces table<br/>Full Claude reasoning<br/>for transparency"]
    end
    
    BR --> Norm
    GT --> Norm
    Norm --> NormRef
    Norm --> NormHyp
    NormRef --> Prompt
    NormHyp --> Prompt
    Prompt --> Claude
    Claude --> Response
    Response --> WERMetrics
    Response --> Traces
```

**Sources:** [stt_benchmark/analysis/semantic_wer.py](), [stt_benchmark/storage/db.py]()

### Semantic WER Rules

Claude is instructed to ignore superficial differences that don't affect meaning:

| Ignored (Not Errors) | Counted (Errors) |
|---------------------|------------------|
| Punctuation differences | Word substitutions changing meaning |
| Capitalization | Hallucinated/nonsense words |
| Contractions ("don't" ↔ "do not") | Missing critical words |
| Singular/plural variations | Wrong names or numbers |
| Filler words ("um", "uh") | Incorrect negations |
| Number format ("3" ↔ "three") | Factual inaccuracies |

**Sources:** [README.md:129-142](), [docs/cli.md:352-366]()

### WER Metrics Schema

| Column | Type | Description |
|--------|------|-------------|
| `sample_id` | TEXT | Links to samples |
| `service_name` | TEXT | STT service evaluated |
| `model_name` | TEXT | Service model configuration |
| `wer` | REAL | Word Error Rate (0.0-1.0+) |
| `substitutions` | INTEGER | Words substituted |
| `deletions` | INTEGER | Words deleted |
| `insertions` | INTEGER | Words inserted |
| `reference_words` | INTEGER | Total reference words |
| `normalized_reference` | TEXT | Normalized ground truth |
| `normalized_hypothesis` | TEXT | Normalized transcription |

**Sources:** [stt_benchmark/storage/db.py]()

### Force Recalculation

After updating ground truth, force WER recalculation:

```bash
uv run stt-benchmark wer --force-recalculate
```

This deletes existing `wer_metrics` entries and recalculates from scratch.

**Sources:** [docs/cli.md:333](), [docs/analysis.md:230-234]()

### Verification

```bash
# Check WER coverage
sqlite3 stt_benchmark_data/results.db \
  "SELECT service_name, COUNT(*) as samples_evaluated 
   FROM wer_metrics 
   GROUP BY service_name;"

# Sample WER results
sqlite3 stt_benchmark_data/results.db \
  "SELECT service_name, AVG(wer) as mean_wer, MIN(wer), MAX(wer) 
   FROM wer_metrics 
   GROUP BY service_name;"
```

**Sources:** [docs/analysis.md:327-336]()

---

## Step 5: Generate Reports

### Command

```bash
# Comparison table across all services
uv run stt-benchmark report

# Detailed report for one service
uv run stt-benchmark report --service deepgram

# Show worst samples
uv run stt-benchmark report --service deepgram --errors 10
```

### What Happens

The `report` command aggregates metrics and generates analysis:

1. **Comparison Mode** (default): Queries all services, calculates statistics, displays table
2. **Detailed Mode** (`--service`): Generates full statistical analysis and CSV export
3. **Error Analysis** (`--errors N`): Shows samples with highest WER

**Sources:** [README.md:74-76](), [docs/cli.md:369-422]()

### Report Generation Flow

```mermaid
graph TB
    subgraph "Data Sources"
        BM["benchmark_results table<br/>TTFS measurements"]
        WER["wer_metrics table<br/>WER calculations"]
        Samples["samples table<br/>Audio metadata"]
    end
    
    subgraph "Statistics Engine"
        Calc["calculate_service_statistics()<br/>• Group by service_name<br/>• Calculate percentiles<br/>• Aggregate WER metrics"]
        
        TTFS["TTFS Statistics:<br/>• Median (50th %ile)<br/>• P95 (95th %ile)<br/>• P99 (99th %ile)"]
        
        WERStats["WER Statistics:<br/>• Mean WER<br/>• Pooled WER<br/>• Perfect count (WER=0)"]
    end
    
    subgraph "Output Formats"
        Table["Comparison Table<br/>Rich formatted console output"]
        Summary["validation_summary.txt<br/>Detailed statistics"]
        CSV["validation_full.csv<br/>Per-sample data"]
    end
    
    BM --> Calc
    WER --> Calc
    Samples --> Calc
    
    Calc --> TTFS
    Calc --> WERStats
    
    TTFS --> Table
    WERStats --> Table
    
    TTFS --> Summary
    WERStats --> Summary
    
    TTFS --> CSV
    WERStats --> CSV
```

**Sources:** [stt_benchmark/cli/commands/report.py](), [stt_benchmark/analysis/statistics.py]()

### Comparison Table Output

The comparison table shows aggregated metrics for all benchmarked services:

| Service | Transcripts | Perfect | WER Mean | Pooled WER | TTFS Median | TTFS P95 | TTFS P99 |
|---------|-------------|---------|----------|------------|-------------|----------|----------|
| deepgram | 998/1000 (99.8%) | 76.5% | 1.71% | 1.62% | 247ms | 298ms | 326ms |
| assemblyai | 998/1000 (99.8%) | 66.8% | 3.49% | 3.49% | 256ms | 362ms | 417ms |
| openai | 993/1000 (99.3%) | 75.9% | 3.24% | 3.06% | 637ms | 965ms | 1655ms |

**Sources:** [README.md:9-20](), [docs/analysis.md:159-174]()

### Metric Definitions

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| **Transcripts** | `successful_results / total_samples` | Service reliability |
| **Perfect** | `samples_with_wer_0 / total_samples` | Zero-error rate |
| **WER Mean** | `AVG(wer)` | Average error rate |
| **Pooled WER** | `SUM(errors) / SUM(reference_words)` | Weighted WER (more stable) |
| **TTFS Median** | `PERCENTILE(ttfb_seconds, 0.5)` | Typical latency |
| **TTFS P95** | `PERCENTILE(ttfb_seconds, 0.95)` | Worst 5% threshold |
| **TTFS P99** | `PERCENTILE(ttfb_seconds, 0.99)` | Worst 1% threshold |

**Sources:** [README.md:36-50](), [stt_benchmark/analysis/statistics.py]()

### Detailed Service Report

When run with `--service`, creates two files in `stt_benchmark_data/`:

1. **validation_summary.txt**: Statistical analysis
   - Service configuration
   - Overall statistics (mean, median, P95, P99)
   - WER distribution
   - Duration-based breakdowns
   - Outlier analysis

2. **validation_full.csv**: Complete per-sample data
   - All fields from `wer_metrics` joined with `benchmark_results`
   - Enables external analysis and filtering

**Sources:** [docs/cli.md:419-422](), [docs/analysis.md:176-185]()

---

## Complete Workflow State Diagram

The following diagram shows data flow through the entire workflow, tracking which database tables are populated at each stage:

```mermaid
stateDiagram-v2
    [*] --> Initialized: Project setup
    
    state "Step 1: Download" as Download {
        Initialized --> DownloadSamples: download command
        DownloadSamples --> SamplesPopulated: samples table populated
    }
    
    state "Step 2: Benchmark" as Benchmark {
        SamplesPopulated --> RunBenchmarks: run command
        RunBenchmarks --> BenchmarksComplete: benchmark_results table populated
    }
    
    state "Step 3: Ground Truth" as GT {
        SamplesPopulated --> GenerateGT: ground-truth command
        GenerateGT --> GTComplete: ground_truths table populated
    }
    
    state "Step 4: WER Calculation" as WER {
        state RequiresBoth <<join>>
        BenchmarksComplete --> RequiresBoth
        GTComplete --> RequiresBoth
        RequiresBoth --> CalculateWER: wer command
        CalculateWER --> WERComplete: wer_metrics table populated
    }
    
    state "Step 5: Reporting" as Reporting {
        WERComplete --> GenerateReports: report command
        GenerateReports --> Complete: All tables available
    }
    
    Complete --> [*]
    
    note right of RequiresBoth
        WER calculation requires
        both benchmark results
        and ground truth
    end note
    
    note right of Complete
        Database contains:
        • samples
        • benchmark_results
        • ground_truths
        • wer_metrics
        • semantic_wer_traces
    end note
```

**Sources:** [docs/analysis.md:1-397](), [README.md:58-76]()

---

## Workflow Checkpoints

At each stage, verify completion before proceeding:

### After Download

```bash
# Expected: Number of samples downloaded
sqlite3 stt_benchmark_data/results.db "SELECT COUNT(*) FROM samples;"

# Verify audio files exist
ls stt_benchmark_data/audio/*.wav | wc -l
```

### After Benchmark

```bash
# Expected: service_count × sample_count results
sqlite3 stt_benchmark_data/results.db \
  "SELECT service_name, COUNT(*) FROM benchmark_results GROUP BY service_name;"

# Check for failures
sqlite3 stt_benchmark_data/results.db \
  "SELECT COUNT(*) FROM benchmark_results WHERE error IS NOT NULL;"
```

### After Ground Truth

```bash
# Expected: All samples have ground truth
sqlite3 stt_benchmark_data/results.db \
  "SELECT COUNT(*) FROM ground_truths;"

# Compare with sample count
sqlite3 stt_benchmark_data/results.db \
  "SELECT 
     (SELECT COUNT(*) FROM samples) as total_samples,
     (SELECT COUNT(*) FROM ground_truths) as with_ground_truth;"
```

### After WER Calculation

```bash
# Expected: Metrics for all service-sample pairs with both results and ground truth
sqlite3 stt_benchmark_data/results.db \
  "SELECT service_name, COUNT(*) FROM wer_metrics GROUP BY service_name;"

# Verify matches benchmark results count
sqlite3 stt_benchmark_data/results.db \
  "SELECT 
     br.service_name,
     COUNT(br.sample_id) as benchmark_count,
     COUNT(wm.sample_id) as wer_count
   FROM benchmark_results br
   LEFT JOIN wer_metrics wm 
     ON br.sample_id = wm.sample_id 
     AND br.service_name = wm.service_name
   WHERE br.error IS NULL
   GROUP BY br.service_name;"
```

**Sources:** [docs/analysis.md:47-121](), [docs/analysis.md:305-342]()

---

## Complete Example Script

A complete benchmarking workflow for 500 samples across three services:

```bash
#!/bin/bash
set -e

SERVICES="deepgram,openai,assemblyai"
NUM_SAMPLES=500

echo "=== STT Benchmark Complete Workflow ==="

# Step 1: Download samples
echo "Step 1/5: Downloading $NUM_SAMPLES samples..."
uv run stt-benchmark download --num-samples $NUM_SAMPLES
echo "✓ Download complete"

# Step 2: Run benchmarks
echo "Step 2/5: Running benchmarks for services: $SERVICES"
uv run stt-benchmark run --services $SERVICES
echo "✓ Benchmarks complete"

# Step 3: Generate ground truth
echo "Step 3/5: Generating ground truth transcriptions..."
uv run stt-benchmark ground-truth
echo "✓ Ground truth complete"

# Step 4: Calculate WER
echo "Step 4/5: Calculating semantic WER..."
uv run stt-benchmark wer
echo "✓ WER calculation complete"

# Step 5: Generate reports
echo "Step 5/5: Generating reports..."
uv run stt-benchmark report

for service in ${SERVICES//,/ }; do
    uv run stt-benchmark report --service $service
    echo "✓ Detailed report generated for $service"
done

echo ""
echo "=== Workflow Complete ==="
echo "Results available in: stt_benchmark_data/"
echo "  • results.db - SQLite database with all metrics"
echo "  • validation_summary.txt - Statistical analysis"
echo "  • validation_full.csv - Complete per-sample data"
```

**Sources:** [docs/analysis.md:366-397]()

---

## Database State After Completion

After successfully completing all workflow steps, the `results.db` database contains:

| Table | Purpose | Record Count |
|-------|---------|--------------|
| `samples` | Audio metadata | N (num samples) |
| `benchmark_results` | TTFS measurements | N × S (num services) |
| `ground_truths` | Reference transcriptions | N |
| `wer_metrics` | Accuracy metrics | N × S |
| `semantic_wer_traces` | Claude reasoning | N × S |

Where N = number of samples, S = number of services benchmarked.

**Sources:** [README.md:213-220](), [stt_benchmark/storage/db.py]()

---

## Next Steps

After completing the basic workflow:

- **Improve Ground Truth Quality**: Use the iterative review workflow ([see Ground Truth Quality Assurance](#6.2))
- **Re-run Benchmarks**: Update services or add more samples ([see Re-running & Updating](#6.4))
- **Generate Visualizations**: Create Pareto frontier plots ([see Pareto Frontier Plots](#7.3))
- **Export for Verification**: Share results with service providers ([see Provider Verification](#9.2))

**Sources:** [docs/analysis.md:199-297](), [docs/cli.md:425-500]()

---

# Page: Ground Truth Quality Assurance

# Ground Truth Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)
- [src/stt_benchmark/cli/ground_truth.py](src/stt_benchmark/cli/ground_truth.py)

</details>



This document describes the workflow for ensuring high-quality ground truth transcriptions through iterative generation, human review, and systematic correction. Ground truth transcriptions serve as the reference standard for calculating Word Error Rate (WER) metrics.

For CLI command reference details, see [ground-truth commands](#3.3). For information about how ground truth is used in WER calculation, see [Semantic WER Evaluation](#5).

## Purpose and Scope

Ground truth quality assurance addresses a fundamental challenge: AI-generated transcriptions, while convenient, may contain errors that would unfairly penalize STT services during evaluation. This workflow provides a systematic approach to:

- Generate initial transcriptions using Gemini
- Review transcriptions with audio playback
- Correct errors while preserving original AI output
- Import corrections with full audit trail
- Make post-import edits to the database

The system supports two approaches: **direct generation** for quick benchmarks and **iterative refinement** for production-quality ground truth.

## Quality Assurance Strategy

### Two-Path Approach

The system provides two workflows with different quality/speed trade-offs:

| Approach | When to Use | Quality Level | Commands |
|----------|-------------|---------------|----------|
| **Direct Generation** | Quick benchmarks, internal testing | Good - AI-generated with no human review | `ground-truth` |
| **Iterative Refinement** | Production benchmarks, published results | Excellent - Human-verified with corrections | `iterate` → `review` → `import` |

**Direct generation** saves transcriptions immediately to the database via `GeminiTranscriber`. Use this when speed matters more than perfect accuracy, or when you trust the AI transcriptions are sufficient.

**Iterative refinement** saves to JSONL files first, enabling batch review and correction before committing to the database. Use this for benchmarks that will be published or shared with providers.

Sources: [docs/analysis.md:200-236](), [docs/cli.md:114-151]()

## Iterative Refinement Workflow

### Workflow State Diagram

```mermaid
stateDiagram-v2
    [*] --> Iterate: "stt-benchmark ground-truth iterate"
    
    state "JSONL Generation" as Gen {
        Iterate --> GeminiTranscriber
        GeminiTranscriber --> SaveJSONL: "Save to ground_truth_runs/"
        SaveJSONL --> MainJSONL: "timestamp.jsonl"
    }
    
    state "Review Phase" as Review {
        MainJSONL --> ListCommand: "stt-benchmark ground-truth list"
        ListCommand --> ReviewCommand: "stt-benchmark ground-truth review <run_id>"
        
        state "Interactive Loop" as Loop {
            ReviewCommand --> LoadExisting: "Load existing reviews/edits"
            LoadExisting --> DisplaySample
            DisplaySample --> PlayAudio: "[p] play"
            PlayAudio --> UserDecision
            
            UserDecision --> Approve: "[a] approve"
            UserDecision --> Edit: "[e] edit"
            UserDecision --> Note: "[n] flag"
            UserDecision --> Skip: "[Enter] skip"
            UserDecision --> Quit: "[q] quit"
            
            Edit --> SaveToNotes: "Write to _notes.jsonl"
            Note --> SaveToNotes
            SaveToNotes --> NextSample
            
            Approve --> NextSample
            Skip --> NextSample
            NextSample --> DisplaySample: "Continue"
        }
        
        Quit --> NotesJSONL: "_notes.jsonl file"
    }
    
    state "Import Phase" as Import {
        MainJSONL --> ImportCommand: "stt-benchmark ground-truth import"
        NotesJSONL --> ImportCommand: "Auto-detected"
        
        ImportCommand --> MergeCorrections: "Merge edits from _notes.jsonl"
        MergeCorrections --> Database: "Store in ground_truths table"
    }
    
    Database --> WERCalculation: "Ready for WER"
    WERCalculation --> [*]
    
    state "Post-Import" as PostImport {
        Database --> EditCommand: "stt-benchmark ground-truth edit"
        EditCommand --> Database: "Direct update"
    }
    
    note right of Gen
        Generates AI transcriptions
        Saves to timestamped JSONL
    end note
    
    note right of Review
        Human review with audio
        Corrections saved separately
    end note
    
    note right of Import
        Merges AI + human corrections
        Full audit trail preserved
    end note
```

Sources: [src/stt_benchmark/cli/ground_truth.py:126-179](), [docs/cli.md:156-221]()

### Step 1: Generate Iteration

The `iterate` command generates AI transcriptions and saves them to a timestamped JSONL file:

```bash
uv run stt-benchmark ground-truth iterate --samples 100
```

This invokes `run_iteration()` which:

1. Loads samples from the database using `Database.get_all_samples()`
2. Transcribes via `GeminiTranscriber.transcribe_batch()`
3. Saves to `stt_benchmark_data/ground_truth_runs/YYYY-MM-DD_HH-MM-SS.jsonl`

The JSONL file contains a header record followed by sample records:

```json
{"type": "header", "model": "gemini-2.0-flash-exp", "num_samples": 100, "created_at": "..."}
{"type": "sample", "sample_id": "abc123", "transcription": "...", "generated_at": "..."}
{"type": "sample", "sample_id": "def456", "transcription": "...", "generated_at": "..."}
```

Sources: [src/stt_benchmark/cli/ground_truth.py:126-179](), [docs/cli.md:156-170]()

### Step 2: List Available Runs

Use the `list` command to see available runs:

```bash
uv run stt-benchmark ground-truth list
```

This reads the `ground_truth_runs/` directory and displays:

```
┏━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┓
┃ Run ID              ┃ Model                 ┃ Samples ┃ Reviewed ┃
┡━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━┩
│ 2026-01-20_14-30-00 │ gemini-2.0-flash-exp  │     100 │     45   │
└─────────────────────┴───────────────────────┴─────────┴──────────┘
```

The "Reviewed" count comes from scanning the corresponding `_notes.jsonl` file.

Sources: [src/stt_benchmark/cli/ground_truth.py:181-217](), [docs/cli.md:223-240]()

### Step 3: Interactive Review

The `review` command provides an interactive interface for reviewing transcriptions with audio playback:

```bash
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00
```

**Requirements**: The `ffplay` command (from ffmpeg) must be available for audio playback.

Sources: [src/stt_benchmark/cli/ground_truth.py:219-263](), [docs/cli.md:242-289]()

## Review Interface

### Data Flow During Review

```mermaid
graph TB
    subgraph "File System"
        MainJSONL["main JSONL<br/>2026-01-20_14-30-00.jsonl"]
        NotesJSONL["sidecar JSONL<br/>2026-01-20_14-30-00_notes.jsonl"]
        AudioFiles["audio/*.pcm<br/>Audio samples"]
    end
    
    subgraph "evaluate_run.run_evaluation()"
        LoadMain["load_run_data()<br/>Parse main JSONL"]
        LoadEdits["load_existing_edits()<br/>Parse _notes.jsonl"]
        ShowSample["Display transcription<br/>Show progress"]
        
        subgraph "User Actions"
            PlayCmd["[p] play<br/>subprocess ffplay"]
            EditCmd["[e] edit<br/>Prompt for correction"]
            ApproveCmd["[a] approve<br/>Mark reviewed"]
            NoteCmd["[n] note<br/>Flag for later"]
            SkipCmd["[Enter] skip"]
            QuitCmd["[q] quit"]
        end
        
        SaveEdit["save_edit()<br/>Append to _notes.jsonl"]
    end
    
    subgraph "Database (for sample lookup)"
        SamplesTable["samples table<br/>sample_id → file_path"]
    end
    
    MainJSONL -->|"Read AI transcriptions"| LoadMain
    NotesJSONL -->|"Resume progress"| LoadEdits
    
    LoadMain --> ShowSample
    LoadEdits --> ShowSample
    
    ShowSample --> PlayCmd
    ShowSample --> EditCmd
    ShowSample --> ApproveCmd
    ShowSample --> NoteCmd
    ShowSample --> SkipCmd
    ShowSample --> QuitCmd
    
    PlayCmd -->|"ffplay -nodisp -autoexit"| AudioFiles
    
    EditCmd --> SaveEdit
    NoteCmd --> SaveEdit
    
    SaveEdit -->|"Append JSONL record"| NotesJSONL
    
    SamplesTable -.->|"Lookup audio path"| PlayCmd
```

Sources: [src/stt_benchmark/cli/ground_truth.py:219-263]()

### Review Controls

| Key | Action | Description |
|-----|--------|-------------|
| `p` | Play audio | Plays audio using `ffplay -nodisp -autoexit` |
| `r` | Replay | Same as play (alternate key) |
| `e` | Edit | Opens text input to correct transcription |
| `a` | Approve | Marks transcription as reviewed (no changes) |
| `n` | Note | Flags sample for later review with optional note |
| `Enter` | Skip | Moves to next sample without action |
| `q` | Quit | Saves progress and exits |

The interface shows:
- Sample ID and progress (e.g., "Sample 23/100")
- Audio duration
- Current AI transcription
- Previous edits (if resuming)

Sources: [docs/cli.md:251-260](), [docs/analysis.md:218-226]()

### Batch Review and Resume

Progress is automatically saved to the `_notes.jsonl` file, enabling batch review across multiple sessions:

```bash
# Session 1: Review 50 samples, press 'q' to quit
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00
# ... review samples 1-50 ...

# Session 2: Automatically resumes from sample 51
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00
# Found 50 existing reviews
# Found 3 existing edits
# Starting from sample 51
```

The `load_existing_edits()` function reads the `_notes.jsonl` file to determine which samples have been reviewed and skips them automatically.

Sources: [docs/cli.md:268-289]()

## File Structure and Data Model

### JSONL File Organization

```
stt_benchmark_data/
└── ground_truth_runs/
    ├── 2026-01-20_14-30-00.jsonl        # Main file (AI transcriptions)
    └── 2026-01-20_14-30-00_notes.jsonl  # Sidecar file (human corrections)
```

**Main JSONL structure** (`timestamp.jsonl`):
```json
{"type": "header", "model": "gemini-2.0-flash-exp", "num_samples": 100, "created_at": "2026-01-20T14:30:00Z"}
{"type": "sample", "sample_id": "abc123", "transcription": "resume playing", "generated_at": "2026-01-20T14:31:05Z"}
```

**Notes JSONL structure** (`timestamp_notes.jsonl`):
```json
{"sample_id": "abc123", "action": "edit", "corrected_text": "resume play", "note": "", "edited_at": "2026-01-20T15:22:10Z"}
{"sample_id": "def456", "action": "approve", "edited_at": "2026-01-20T15:22:15Z"}
{"sample_id": "ghi789", "action": "note", "note": "unclear audio", "edited_at": "2026-01-20T15:22:20Z"}
```

**Key design decisions:**
- Main JSONL contains only AI transcriptions (never modified)
- Notes JSONL contains human actions (edits, approvals, flags)
- Both files required for complete audit trail
- Import process merges both automatically

Sources: [src/stt_benchmark/cli/ground_truth.py:418-427](), [docs/cli.md:196-220]()

### Ground Truth Database Schema

The `ground_truths` table stores the final merged results:

| Column | Type | Description |
|--------|------|-------------|
| `sample_id` | TEXT PRIMARY KEY | Links to samples table |
| `text` | TEXT | **Corrected text** (used for WER) |
| `model_used` | TEXT | Gemini model name |
| `generated_at` | TIMESTAMP | When AI generated transcription |
| `verified_by` | TEXT | `"human"` if corrected, `NULL` if AI-only |
| `verified_at` | TIMESTAMP | When human correction made |
| `original_text` | TEXT | **Original AI text** (preserved for audit) |

**Critical distinction**: The `text` column contains the **corrected** text (if edited) or AI text (if approved as-is). The `original_text` column always preserves the AI's original output.

Sources: [src/stt_benchmark/cli/ground_truth.py:503-525]()

## Import and Correction Merging

### Import Process Flow

```mermaid
graph TB
    subgraph "Input Files"
        MainJSONL["main JSONL<br/>(AI transcriptions)"]
        NotesJSONL["_notes.jsonl<br/>(human corrections)"]
    end
    
    subgraph "import_command() - cli/ground_truth.py"
        ParsePath["Parse JSONL path<br/>Check file exists"]
        CheckNotes["Check for _notes.jsonl<br/>load_existing_edits()"]
        InitDB["Initialize Database<br/>get_all_samples()"]
        
        subgraph "Per-Sample Processing"
            ReadRecord["Read JSONL record<br/>Parse sample_id + transcription"]
            CheckExists["Sample in database?"]
            CheckForce["--force flag?"]
            CheckExistingGT["get_ground_truth()<br/>Already imported?"]
            LookupEdit["Find in human_edits dict<br/>By sample_id"]
            
            state "Merge Logic" as Merge {
                HasEdit["Has human edit?"]
                UseEdited["Create GroundTruth<br/>text = corrected_text<br/>original_text = AI text<br/>verified_by = 'human'"]
                UseAI["Create GroundTruth<br/>text = AI transcription<br/>original_text = NULL<br/>verified_by = NULL"]
            }
            
            SaveDB["insert_ground_truth()<br/>Save to ground_truths table"]
        end
        
        Summary["Print summary:<br/>imported count<br/>corrections count<br/>skipped count"]
    end
    
    subgraph "Database"
        GroundTruthsTable["ground_truths table"]
    end
    
    MainJSONL --> ParsePath
    ParsePath --> CheckNotes
    CheckNotes -->|"Found"| NotesJSONL
    NotesJSONL --> InitDB
    CheckNotes -->|"Not found"| InitDB
    
    InitDB --> ReadRecord
    ReadRecord --> CheckExists
    CheckExists -->|"No"| Summary
    CheckExists -->|"Yes"| CheckForce
    
    CheckForce -->|"False"| CheckExistingGT
    CheckExistingGT -->|"Exists"| Summary
    CheckExistingGT -->|"Not exists"| LookupEdit
    CheckForce -->|"True"| LookupEdit
    
    LookupEdit --> Merge
    Merge --> HasEdit
    HasEdit -->|"Yes"| UseEdited
    HasEdit -->|"No"| UseAI
    
    UseEdited --> SaveDB
    UseAI --> SaveDB
    
    SaveDB --> GroundTruthsTable
    SaveDB --> ReadRecord
```

Sources: [src/stt_benchmark/cli/ground_truth.py:367-546]()

### Import Command Usage

**Basic import** (merges corrections automatically):
```bash
uv run stt-benchmark ground-truth import stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl
```

**Import with force overwrite**:
```bash
uv run stt-benchmark ground-truth import stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl --force
```

**Import to test database**:
```bash
uv run stt-benchmark ground-truth import stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl --test
```

**Important**: Always import the **main JSONL file**, not the `_notes.jsonl` file. The import command automatically detects and merges the notes file.

Sources: [docs/cli.md:172-221](), [src/stt_benchmark/cli/ground_truth.py:367-385]()

### Correction Merging Logic

The import process merges corrections using this algorithm:

1. **Load corrections**: Call `load_existing_edits(notes_path)` to build `human_edits` dictionary keyed by `sample_id`
2. **For each sample in main JSONL**:
   - Check if sample exists in database (skip if not)
   - Check if ground truth already exists (skip unless `--force`)
   - Look up `sample_id` in `human_edits` dictionary
   - **If human edit found**:
     - `text` = `corrected_text` from notes file
     - `original_text` = `transcription` from main file
     - `verified_by` = `"human"`
     - `verified_at` = `edited_at` timestamp
   - **If no human edit**:
     - `text` = `transcription` from main file
     - `original_text` = `NULL`
     - `verified_by` = `NULL`
3. Call `db.insert_ground_truth(gt)` to persist

**Output example**:
```
Found 12 human corrections in notes file
Model: gemini-2.0-flash-exp
Total samples in file: 100

✓ Imported 100 ground truth transcriptions
  (12 with human corrections)

Ground truth coverage: 100/1000 samples
```

Sources: [src/stt_benchmark/cli/ground_truth.py:418-528](), [docs/cli.md:196-220]()

## Post-Import Corrections

### Using the Edit Command

After importing ground truth, you can make direct corrections to the database using the `edit` command:

```bash
# Interactive mode (prompts for new text)
uv run stt-benchmark ground-truth edit f3464b75

# Direct mode (provide text on command line)
uv run stt-benchmark ground-truth edit f3464b75 --text "resume playing"

# Partial sample IDs work (matches prefix)
uv run stt-benchmark ground-truth edit f346 --text "resume playing"
```

The `edit` command:
1. Finds the sample by ID prefix using `db.get_all_samples()`
2. Displays current ground truth via `db.get_ground_truth(sample_id)`
3. Prompts for new text (if not provided via `--text`)
4. Updates using `db.update_ground_truth_text(sample_id, new_text, verified_by="human")`

**Audit trail**: The original AI text is preserved in the `original_text` column, and `verified_by` is set to `"human"`.

Sources: [src/stt_benchmark/cli/ground_truth.py:265-364](), [docs/cli.md:290-316]()

### Recalculating WER After Corrections

After making any corrections to ground truth (via `import --force` or `edit`), recalculate WER:

```bash
# Recalculate for all services
uv run stt-benchmark wer --force-recalculate

# Recalculate for specific services
uv run stt-benchmark wer --services deepgram,openai --force-recalculate
```

The `--force-recalculate` flag deletes existing WER metrics and recomputes them using the updated ground truth.

Sources: [docs/cli.md:617-628](), [docs/analysis.md:230-234]()

## Best Practices

### Workflow Recommendations

| Scenario | Recommended Approach |
|----------|---------------------|
| **Internal testing** | Direct generation: `ground-truth` command |
| **Published benchmarks** | Iterative refinement: `iterate` → `review` → `import` |
| **Large sample sets** | Batch review across multiple sessions |
| **Found errors post-import** | Use `edit` command for quick fixes |
| **Systematic re-review** | Re-run `review` on same run, then `import --force` |

### Review Efficiency Tips

1. **Batch review in sessions**: Press `q` to quit anytime, resume later automatically
2. **Use audio playback**: Press `p` to verify unclear transcriptions
3. **Focus on edits**: Use `a` to approve correct transcriptions quickly
4. **Flag for later**: Use `n` to mark samples needing more investigation
5. **Partial IDs for editing**: Use first few characters of sample ID for faster lookups

### Quality Metrics

Track these metrics to assess ground truth quality:

```bash
# Check verification rate
sqlite3 stt_benchmark_data/results.db "
  SELECT 
    COUNT(*) as total,
    SUM(CASE WHEN verified_by = 'human' THEN 1 ELSE 0 END) as verified,
    ROUND(100.0 * SUM(CASE WHEN verified_by = 'human' THEN 1 ELSE 0 END) / COUNT(*), 1) as pct_verified
  FROM ground_truths
"
```

**Target**: For published benchmarks, aim for 100% human verification on samples used for WER calculation.

Sources: [docs/analysis.md:200-236]()

### Test Database Workflow

Use the test database for quality assurance testing without affecting production data:

```bash
# 1. Run test benchmarks
uv run stt-benchmark run --test --limit 100

# 2. Import ground truth to test DB
uv run stt-benchmark ground-truth import stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl --test

# 3. Calculate WER on test data
uv run stt-benchmark wer --test

# 4. Review results
uv run stt-benchmark report --test

# 5. Clean up when done
rm stt_benchmark_data/test_results.db
```

This allows testing the quality assurance workflow without polluting production ground truth.

Sources: [docs/cli.md:532-576]()

---

# Page: Test vs Production Databases

# Test vs Production Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)
- [src/stt_benchmark/cli/benchmark.py](src/stt_benchmark/cli/benchmark.py)

</details>



## Purpose & Scope

This page explains the dual-database architecture that enables risk-free testing of service configurations, API integrations, and benchmark experiments without affecting production benchmark data. The system uses separate SQLite databases for production (`results.db`) and testing (`test_results.db`) with controlled data sharing.

For step-by-step workflows using the test database, see [Testing Service Configurations](#6.1). For database schema details, see [Database Schema](#8.1).

---

## Dual-Database Architecture

The benchmark system maintains two completely independent SQLite databases:

| Database | File Path | Purpose |
|----------|-----------|---------|
| **Production** | `stt_benchmark_data/results.db` | Production benchmark data, ground truth, and WER metrics |
| **Test** | `stt_benchmark_data/test_results.db` | Isolated testing environment for experiments |

Both databases share identical schemas but operate independently. Audio files stored in `stt_benchmark_data/audio/` are shared by reference between databases.

### Database File Structure

```mermaid
graph TB
    subgraph DataDir["stt_benchmark_data/"]
        ProdDB[("results.db<br/>(Production)")]
        TestDB[("test_results.db<br/>(Test)")]
        
        subgraph AudioDir["audio/"]
            Audio1["sample1.pcm"]
            Audio2["sample2.pcm"]
            AudioN["..."]
        end
        
        subgraph GTRuns["ground_truth_runs/"]
            JSONL1["2026-01-20_14-30-00.jsonl"]
            JSONL2["2026-01-20_14-30-00_notes.jsonl"]
        end
    end
    
    ProdDB -.->|"references by path"| AudioDir
    TestDB -.->|"references by path"| AudioDir
    
    GTRuns -.->|"can import to"| ProdDB
    GTRuns -.->|"can import to"| TestDB
    
    style ProdDB fill:#f9f9f9
    style TestDB fill:#f9f9f9
    style AudioDir fill:#f0f0f0
    style GTRuns fill:#f0f0f0
```

**Sources:** [docs/cli.md:517-527](), [src/stt_benchmark/cli/benchmark.py:96-103]()

---

## Schema Isolation

Each database contains identical table structures with no cross-database foreign keys:

```mermaid
graph LR
    subgraph ProdTables["results.db Tables"]
        PS["samples"]
        PBR["benchmark_results"]
        PGT["ground_truths"]
        PWM["wer_metrics"]
        PSW["semantic_wer_traces"]
    end
    
    subgraph TestTables["test_results.db Tables"]
        TS["samples"]
        TBR["benchmark_results"]
        TGT["ground_truths"]
        TWM["wer_metrics"]
        TSW["semantic_wer_traces"]
    end
    
    PS -.->|"one-time copy"| TS
    
    style ProdTables fill:#f9f9f9
    style TestTables fill:#f9f9f9
```

The test database never writes back to production. All changes remain isolated.

**Sources:** [docs/cli.md:517-527]()

---

## Using the --test Flag

### Commands Supporting --test

All primary commands support the `--test` flag for database isolation:

| Command | Test Flag Behavior |
|---------|-------------------|
| `run` | Stores benchmark results in test database |
| `ground-truth import` | Imports ground truth to test database |
| `wer` | Calculates WER using test database data |
| `report` | Displays results from test database |
| `export` | Exports data from test database |

**Note:** The `download` command does **not** use `--test` because audio samples are shared between databases via filesystem references.

### Enabling Test Mode

Add `--test` or `-t` to any supported command:

```bash
# Test mode benchmark
uv run stt-benchmark run --test --services deepgram --limit 10

# Test mode WER calculation
uv run stt-benchmark wer --test

# Test mode reporting
uv run stt-benchmark report --test
```

**Sources:** [docs/cli.md:74](), [src/stt_benchmark/cli/benchmark.py:61-66]()

---

## Data Sharing and Isolation

### Automatic Sample Copy

When you first run a command with `--test`, the system automatically copies sample metadata from the production database:

```mermaid
sequenceDiagram
    participant CLI as CLI Command<br/>--test flag
    participant TestDB as test_results.db
    participant ProdDB as results.db
    participant FS as Filesystem<br/>audio/
    
    CLI->>TestDB: initialize()
    TestDB->>TestDB: Check samples table
    
    alt samples table empty
        TestDB->>ProdDB: copy_samples_from(results.db)
        ProdDB-->>TestDB: Sample metadata<br/>(sample_id, audio_path, duration)
        TestDB->>TestDB: INSERT INTO samples
        Note over TestDB: Audio paths still reference<br/>shared audio/ directory
    end
    
    TestDB-->>CLI: Ready for testing
    CLI->>FS: Read audio files<br/>via copied paths
```

**Key Points:**
- Sample metadata (ID, path, duration) is copied once on first `--test` usage
- Audio files themselves are **not** copied—both databases reference the same PCM files
- Subsequent `--test` runs skip the copy if samples already exist

**Sources:** [src/stt_benchmark/cli/benchmark.py:105-110]()

### Ground Truth Must Be Imported Separately

**Critical:** Ground truth is **never** automatically copied to the test database. You must explicitly import it:

```bash
# This will NOT work - test database has no ground truth yet
uv run stt-benchmark run --test --services deepgram --limit 10
uv run stt-benchmark wer --test
# ❌ Error: No ground truth available

# Correct workflow - import ground truth first
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl \
  --test

# Now WER calculation works
uv run stt-benchmark wer --test
```

### Data Isolation Matrix

| Data Type | Storage Location | Shared? | Auto-Copied? | Manual Import? |
|-----------|------------------|---------|--------------|----------------|
| Audio files | `audio/*.pcm` | ✅ Yes | N/A | N/A |
| Sample metadata | `samples` table | ❌ No | ✅ Yes (once) | ❌ No |
| Benchmark results | `benchmark_results` | ❌ No | ❌ No | ❌ No |
| Ground truth | `ground_truths` | ❌ No | ❌ No | ✅ Yes |
| WER metrics | `wer_metrics` | ❌ No | ❌ No | ❌ No |
| Semantic traces | `semantic_wer_traces` | ❌ No | ❌ No | ❌ No |

**Sources:** [docs/cli.md:517-527](), [src/stt_benchmark/cli/benchmark.py:105-110]()

---

## Common Use Cases

### 1. Testing Service Configurations

Validate API keys and service configurations without polluting production data:

```bash
# Test all configured services with 1 sample each
uv run stt-benchmark run --test --limit 1 --no-skip-existing

# View results (transcriptions only, no WER)
uv run stt-benchmark report --test
```

**When to use:** Setting up new services, verifying API endpoints, debugging authentication issues.

### 2. Testing New Pipecat Versions

Test updated Pipecat dependencies before upgrading production benchmarks:

```bash
# Update Pipecat in development environment
uv pip install pipecat-ai@latest

# Run test benchmarks
uv run stt-benchmark run --test --services deepgram,openai --limit 50

# Compare with production
uv run stt-benchmark report        # Production results
uv run stt-benchmark report --test # Test results
```

**When to use:** Before upgrading dependencies, testing beta features, validating breaking changes.

### 3. Experimenting with WER Parameters

Test changes to semantic WER evaluation without affecting production metrics:

```bash
# Import ground truth to test database
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl \
  --test

# Calculate WER with test data
uv run stt-benchmark wer --test

# Compare results
uv run stt-benchmark report --test --service deepgram
```

**When to use:** Testing Claude prompt changes, validating normalization logic, debugging WER calculations.

### 4. Full End-to-End Testing

Run complete benchmark workflow including WER calculation:

```bash
# 1. Benchmark services (samples auto-copied on first run)
uv run stt-benchmark run --test --services deepgram,openai --limit 100

# 2. Import ground truth to test database
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl \
  --test

# 3. Calculate semantic WER
uv run stt-benchmark wer --test

# 4. Generate reports
uv run stt-benchmark report --test
uv run stt-benchmark report --test --service deepgram

# 5. Clean up when done
rm stt_benchmark_data/test_results.db
```

**When to use:** Full validation before production runs, regression testing, CI/CD pipelines.

**Sources:** [docs/cli.md:530-578]()

---

## Common Pitfalls

### Pitfall 1: Missing Ground Truth in Test Database

**Symptom:**
```bash
$ uv run stt-benchmark wer --test
✓ No WER metrics calculated (no ground truth available)
```

**Cause:** Ground truth is not automatically copied to test database.

**Solution:** Import ground truth explicitly:
```bash
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl \
  --test
```

### Pitfall 2: Inconsistent --test Flag Usage

**Symptom:** Commands appear to show no results or unexpected data.

**Cause:** Mixing commands with and without `--test` flag—they read from different databases.

**Solution:** Use `--test` consistently across all commands in a test workflow:
```bash
# All commands must use --test
uv run stt-benchmark run --test --services deepgram --limit 10
uv run stt-benchmark wer --test
uv run stt-benchmark report --test
```

### Pitfall 3: Expecting Automatic Sync

**Symptom:** Changes in production database don't appear in test database (or vice versa).

**Cause:** The databases are completely isolated—no automatic synchronization occurs.

**Solution:** This is by design. To refresh test data:
```bash
# Delete test database to start fresh
rm stt_benchmark_data/test_results.db

# Next --test command will re-copy samples from production
uv run stt-benchmark run --test --services deepgram --limit 1
```

### Pitfall 4: Forgetting to Clean Up

**Symptom:** Test database grows large and consumes disk space.

**Cause:** Test database is not automatically deleted after testing.

**Solution:** Manually delete test database when done:
```bash
# Safe to delete - does not affect production
rm stt_benchmark_data/test_results.db
```

**Sources:** [docs/cli.md:530-578]()

---

## Implementation Details

### Database Path Resolution

The `--test` flag modifies the database path in the CLI layer:

```
[src/stt_benchmark/cli/benchmark.py:96-103]()

if test:
    db_path = config.data_dir / "test_results.db"

db = Database(db_path=db_path)
```

When `db_path` is `None`, the `Database` class defaults to `results.db`. When a custom path is provided, it uses that instead. This simple mechanism provides complete isolation without complex logic.

### Sample Copy Implementation

Sample copying is handled by the `Database` class:

```
[src/stt_benchmark/cli/benchmark.py:105-110]()

if test:
    main_db_path = config.results_db
    copied = await db.copy_samples_from(main_db_path)
    if copied > 0:
        console.print(f"[dim]Copied {copied} samples from main database[/dim]")
```

The `copy_samples_from()` method:
1. Opens the source database
2. Reads all records from the `samples` table
3. Inserts them into the test database's `samples` table
4. Returns the count of copied records
5. Only copies if the test database's `samples` table is empty

**Sources:** [src/stt_benchmark/cli/benchmark.py:96-110]()

---

## Workflow State Diagram

```mermaid
stateDiagram-v2
    [*] --> NoTestDB: First --test command
    
    state "Test Database Creation" as Create {
        NoTestDB --> InitTestDB: Initialize test_results.db
        InitTestDB --> CopySamples: Copy samples from results.db
        CopySamples --> ReadyNoGT: Samples copied
    }
    
    state "Ready for Testing" as Ready {
        ReadyNoGT --> RunBenchmarks: run --test
        RunBenchmarks --> HasResults: Results stored
        
        HasResults --> ImportGT: ground-truth import --test
        ImportGT --> HasGT: Ground truth available
        
        HasGT --> CalcWER: wer --test
        CalcWER --> HasWER: WER metrics stored
        
        HasWER --> ViewResults: report --test
        ViewResults --> HasWER: Continue testing
        
        HasResults --> ViewResultsNoWER: report --test (no WER)
        ViewResultsNoWER --> HasResults: Continue without WER
    }
    
    HasWER --> Cleanup: rm test_results.db
    HasResults --> Cleanup: rm test_results.db
    Cleanup --> [*]
    
    note right of ReadyNoGT
        Cannot calculate WER
        without ground truth
    end note
    
    note right of HasGT
        Full testing capabilities:
        - Benchmarks
        - WER calculation
        - Reports with accuracy
    end note
```

**Sources:** [docs/cli.md:530-578](), [src/stt_benchmark/cli/benchmark.py:96-110]()

---

## Comparison: Test vs Production Workflows

### Production Workflow

```bash
# Production: Complete benchmark with permanent data
uv run stt-benchmark download --num-samples 1000
uv run stt-benchmark run --services deepgram,openai
uv run stt-benchmark ground-truth iterate --samples 1000
uv run stt-benchmark ground-truth review <run_id>
uv run stt-benchmark ground-truth import <path>.jsonl
uv run stt-benchmark wer
uv run stt-benchmark report
```

**Database:** `results.db`  
**Purpose:** Permanent benchmark data for analysis and publication  
**Cleanup:** Never delete—this is your source of truth

### Test Workflow

```bash
# Test: Safe experimentation without affecting production
uv run stt-benchmark run --test --services deepgram --limit 10
uv run stt-benchmark ground-truth import <path>.jsonl --test
uv run stt-benchmark wer --test
uv run stt-benchmark report --test

# Clean up when done
rm stt_benchmark_data/test_results.db
```

**Database:** `test_results.db`  
**Purpose:** Temporary testing and validation  
**Cleanup:** Delete when testing is complete

**Sources:** [docs/cli.md:580-628](), [docs/analysis.md:1-397]()

---

# Page: Re-running & Updating

# Re-running & Updating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



This page explains how to re-run benchmarks, update ground truth transcriptions, and force recalculation of metrics in the STT Benchmark system. Understanding these workflows is essential for handling errors, improving data quality, and managing incremental updates to benchmark data.

For the complete initial benchmarking workflow, see [Complete Benchmarking Workflow](#6.1). For managing test vs production environments, see [Test vs Production Databases](#6.3).

## Purpose and Scope

This documentation covers:
- Re-running benchmarks when samples fail or when testing new configurations
- Updating ground truth transcriptions after human review
- Force recalculation of WER metrics
- Handling gaps and errors in benchmark data
- Incremental download and benchmark workflows

## Skip-Existing Behavior

By default, all benchmark commands skip samples that already have results in the database. This prevents redundant API calls and enables incremental workflows.

### Default Skip Behavior

```bash
# Only processes samples without benchmark results
uv run stt-benchmark run --services deepgram

# Only processes samples without ground truth
uv run stt-benchmark ground-truth

# Only processes samples without WER metrics
uv run stt-benchmark wer
```

The skip logic checks the database before processing each sample:

| Command | Skips When | Table Checked |
|---------|------------|---------------|
| `run` | `benchmark_results` exists for service | `benchmark_results` |
| `ground-truth` | `ground_truths` entry exists | `ground_truths` |
| `wer` | `wer_metrics` exists for service | `wer_metrics` |

**Sources:** [docs/cli.md:72-73](), [docs/cli.md:99-100](), [docs/analysis.md:96-101]()

### Decision Flow for Skip-Existing

```mermaid
flowchart TD
    Start["Process Sample"] --> CheckDB{"Result exists<br/>in database?"}
    
    CheckDB -->|"Yes"| CheckFlag{"--skip-existing<br/>or<br/>--no-skip-existing?"}
    CheckDB -->|"No"| Process["Execute benchmark/<br/>ground-truth/WER"]
    
    CheckFlag -->|"--skip-existing<br/>(default)"| Skip["Skip sample<br/>(logged)"]
    CheckFlag -->|"--no-skip-existing"| Process
    
    Process --> Store["Store result<br/>in database"]
    Store --> Next["Next sample"]
    Skip --> Next
    
    Next --> Done["Complete"]
```

**Sources:** [docs/cli.md:72-73](), [docs/cli.md:99-100]()

## Re-running Benchmarks

### Filling Gaps After Errors

When benchmark runs fail on some samples (network errors, API timeouts, service issues), re-run without any flags to fill gaps:

```bash
# Check for errors
sqlite3 stt_benchmark_data/results.db \
  "SELECT service_name, COUNT(*) FROM benchmark_results 
   WHERE error IS NOT NULL GROUP BY service_name;"

# Re-run will only process failed samples
uv run stt-benchmark run --services deepgram
```

The `run` command automatically skips samples with existing successful results, only processing samples that:
1. Have no entry in `benchmark_results`
2. Have an entry with `error IS NOT NULL`

**Sources:** [docs/analysis.md:88-101]()

### Force Re-running All Samples

To re-benchmark all samples regardless of existing results:

```bash
# Re-run specific service
uv run stt-benchmark run --services deepgram --no-skip-existing

# Re-run multiple services
uv run stt-benchmark run --services deepgram,openai --no-skip-existing

# Re-run with limit (useful for testing)
uv run stt-benchmark run --services deepgram --limit 10 --no-skip-existing
```

**Common use cases:**
- Testing new Pipecat versions to compare TTFS measurements
- Testing different VAD parameters (`--vad-stop-secs`)
- Verifying service configuration changes
- Re-measuring after service provider updates

**Sources:** [docs/cli.md:99-100]()

### Re-running in Test Environment

When testing configurations without affecting production data:

```bash
# Test new service configuration
uv run stt-benchmark run --test --services new_service --limit 5 --no-skip-existing

# Compare two services in test environment
uv run stt-benchmark run --test --services deepgram,assemblyai --limit 100

# View test results
uv run stt-benchmark report --test
```

See [Test vs Production Databases](#6.3) for details on the `--test` flag.

**Sources:** [docs/cli.md:106-109](), [docs/cli.md:536-549]()

## Updating Ground Truth

### Workflow Mapping: Ground Truth Updates

```mermaid
flowchart LR
    subgraph "Initial Generation"
        Direct["ground-truth<br/>(direct to DB)"]
        Iterate["ground-truth iterate<br/>(save to JSONL)"]
    end
    
    subgraph "Review & Correction"
        Review["ground-truth review<br/>run_id"]
        Edit["ground-truth edit<br/>sample_id"]
    end
    
    subgraph "Database Updates"
        Import["ground-truth import<br/>file.jsonl"]
        DirectEdit["Direct DB update<br/>via edit command"]
    end
    
    subgraph "Database Tables"
        GT_Table["ground_truths table"]
    end
    
    Direct -->|"Writes to"| GT_Table
    Iterate -->|"Creates"| JSONL["run_id.jsonl"]
    JSONL -->|"Input to"| Review
    Review -->|"Creates"| Notes["run_id_notes.jsonl"]
    JSONL -->|"Merges with"| Notes
    Notes -->|"Input to"| Import
    Import -->|"Writes to"| GT_Table
    Edit -->|"Updates"| GT_Table
    DirectEdit -->|"Updates"| GT_Table
    
    GT_Table -->|"Used by"| WER["wer command"]
```

**Sources:** [docs/cli.md:114-152](), [docs/cli.md:172-222](), [docs/cli.md:290-315]()

### Re-importing Ground Truth with Corrections

After using `ground-truth review` to make corrections:

```bash
# 1. Review transcriptions (creates _notes.jsonl with edits)
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00

# 2. Re-import with --force to overwrite existing entries
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl \
  --force
```

The `--force` flag is required when updating samples that already have ground truth in the database. Without it, existing entries are skipped.

**How merging works:**
1. Import command reads the main JSONL file
2. Automatically looks for corresponding `_notes.jsonl` file
3. Applies human corrections from notes file
4. Stores corrected text in database with `verified_by: human`

**Sources:** [docs/cli.md:180-181](), [docs/cli.md:189-190](), [docs/cli.md:196-221]()

### Editing Ground Truth After Import

For quick fixes to already-imported ground truth:

```bash
# Interactive mode (prompts for new text)
uv run stt-benchmark ground-truth edit f3464b75

# Direct mode (provide text in command)
uv run stt-benchmark ground-truth edit f3464b75 --text "Resume playing"

# Partial sample ID (matches prefix)
uv run stt-benchmark ground-truth edit f346 --text "Resume playing"
```

This directly updates the `ground_truths` table without requiring a full re-import cycle.

**Sources:** [docs/cli.md:290-315](), [docs/cli.md:630-641]()

### Batch Corrections Workflow

For correcting multiple samples discovered during analysis:

```bash
# 1. Identify problematic samples
uv run stt-benchmark report --service deepgram --errors 20

# 2. Review the ground truth run that needs corrections
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00

# 3. Re-import with corrections
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl \
  --force

# 4. Recalculate WER (see next section)
uv run stt-benchmark wer --force-recalculate
```

**Sources:** [docs/cli.md:616-628](), [docs/analysis.md:189-197](), [docs/analysis.md:292-296]()

## Force Recalculation of WER

### When to Force Recalculate

WER must be recalculated when:
- Ground truth transcriptions have been updated
- You want to test a different Claude model or prompt
- Debugging WER calculation issues
- Verifying semantic WER traces

### Basic Force Recalculation

```bash
# Recalculate for all services
uv run stt-benchmark wer --force-recalculate

# Recalculate for specific services
uv run stt-benchmark wer --services deepgram,openai --force-recalculate

# Recalculate in test database
uv run stt-benchmark wer --test --force-recalculate
```

**What happens:**
1. Deletes existing `wer_metrics` entries for the specified services
2. Deletes corresponding `semantic_wer_traces` entries
3. Re-runs Claude evaluation on all benchmark results
4. Stores fresh WER metrics and reasoning traces

**Sources:** [docs/cli.md:333-335](), [docs/cli.md:343-346](), [docs/analysis.md:138-145]()

### WER Recalculation Flow

```mermaid
flowchart TD
    Start["wer command<br/>--force-recalculate"] --> Delete["Delete from<br/>wer_metrics table"]
    Delete --> DeleteTraces["Delete from<br/>semantic_wer_traces table"]
    
    DeleteTraces --> Query["Query benchmark_results<br/>+ ground_truths"]
    
    Query --> Loop["For each<br/>service + sample"]
    
    Loop --> Normalize["Normalize text<br/>(punctuation, case)"]
    Normalize --> Claude["Call Claude API<br/>semantic comparison"]
    Claude --> Parse["Parse WER response<br/>(S/D/I counts)"]
    
    Parse --> Store1["Insert into<br/>wer_metrics"]
    Parse --> Store2["Insert into<br/>semantic_wer_traces"]
    
    Store1 --> Next{"More samples?"}
    Store2 --> Next
    
    Next -->|"Yes"| Loop
    Next -->|"No"| Done["Complete"]
```

**Sources:** [docs/cli.md:333-351](), [docs/analysis.md:125-153]()

## Complete Update Scenarios

### Scenario 1: Incremental Downloads and Benchmarks

Adding more samples to an existing benchmark:

```bash
# Initial: Download 500 samples
uv run stt-benchmark download --num-samples 500 --seed 42

# Run benchmarks
uv run stt-benchmark run --services deepgram,openai

# Later: Add 500 more samples (offset skips first 500)
uv run stt-benchmark download --num-samples 500 --offset 500 --seed 42

# Run benchmarks on new samples only (auto-skips existing)
uv run stt-benchmark run --services deepgram,openai

# Generate ground truth for new samples (auto-skips existing)
uv run stt-benchmark ground-truth

# Calculate WER for new samples (auto-skips existing)
uv run stt-benchmark wer
```

**Sources:** [docs/cli.md:38-39](), [docs/cli.md:51-52]()

### Scenario 2: Correcting Ground Truth Post-Analysis

After discovering ground truth errors through analysis:

```bash
# 1. Run analysis and identify issues
uv run stt-benchmark report --service deepgram --errors 10

# 2. Review specific samples with high WER
uv run stt-benchmark ground-truth review 2026-01-20_14-30-00

# 3. Make corrections in review tool (edits saved to _notes.jsonl)

# 4. Re-import with force to apply corrections
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl \
  --force

# 5. Force recalculate WER with updated ground truth
uv run stt-benchmark wer --force-recalculate

# 6. Verify improvements
uv run stt-benchmark report
```

**Sources:** [docs/cli.md:616-628](), [docs/analysis.md:189-234]()

### Scenario 3: Testing New Pipecat Version

When updating Pipecat to compare TTFS measurements:

```bash
# 1. Run with current Pipecat version
uv run stt-benchmark run --services deepgram --limit 100
uv run stt-benchmark report --service deepgram

# 2. Update Pipecat
uv pip install --upgrade pipecat-ai

# 3. Re-run benchmarks (overwrites previous results)
uv run stt-benchmark run --services deepgram --limit 100 --no-skip-existing

# 4. Compare results
uv run stt-benchmark report --service deepgram
```

**Sources:** [docs/cli.md:99-100]()

### Scenario 4: Handling Service API Changes

When a service updates their API or models:

```bash
# 1. Test new configuration in test database
uv run stt-benchmark run --test --services deepgram --limit 50

# 2. Import ground truth to test database
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-20_14-30-00.jsonl \
  --test

# 3. Calculate WER in test database
uv run stt-benchmark wer --test

# 4. Compare test vs production
uv run stt-benchmark report --test
uv run stt-benchmark report

# 5. If satisfied, run in production
uv run stt-benchmark run --services deepgram --no-skip-existing
uv run stt-benchmark wer --services deepgram --force-recalculate
```

**Sources:** [docs/cli.md:550-577]()

## Database State After Updates

Understanding which tables are affected by each update operation:

| Operation | Affected Tables | Behavior |
|-----------|-----------------|----------|
| `run --no-skip-existing` | `benchmark_results` | Overwrites existing entries |
| `ground-truth --force` | `ground_truths` | Overwrites existing entries |
| `ground-truth import --force` | `ground_truths` | Overwrites existing entries |
| `ground-truth edit` | `ground_truths` | Updates single entry |
| `wer --force-recalculate` | `wer_metrics`, `semantic_wer_traces` | Deletes then recreates |

**Sources:** [docs/cli.md:128-129](), [docs/cli.md:180-181](), [docs/cli.md:333-335]()

## Common Update Patterns

### Pattern 1: Quality Improvement Cycle

```bash
# Iterate on ground truth quality
while [ quality_not_acceptable ]; do
  # Review and correct
  uv run stt-benchmark ground-truth review <run_id>
  
  # Re-import corrections
  uv run stt-benchmark ground-truth import \
    stt_benchmark_data/ground_truth_runs/<run_id>.jsonl --force
  
  # Recalculate WER
  uv run stt-benchmark wer --force-recalculate
  
  # Check quality
  uv run stt-benchmark report
done
```

**Sources:** [docs/analysis.md:202-234](), [docs/cli.md:616-628]()

### Pattern 2: Gap Filling

```bash
# Check for gaps
sqlite3 stt_benchmark_data/results.db "
  SELECT s.sample_id 
  FROM samples s 
  LEFT JOIN benchmark_results br 
    ON s.sample_id = br.sample_id 
    AND br.service_name = 'deepgram'
  WHERE br.sample_id IS NULL
  LIMIT 10;"

# Fill gaps (auto-skips existing)
uv run stt-benchmark run --services deepgram
uv run stt-benchmark wer --services deepgram
```

**Sources:** [docs/analysis.md:88-101](), [docs/analysis.md:306-337]()

### Pattern 3: Single Sample Fix

```bash
# Fix ground truth for one sample
uv run stt-benchmark ground-truth edit abc123 --text "Correct transcription"

# Recalculate WER for affected services
uv run stt-benchmark wer --force-recalculate

# Verify fix in detailed report
uv run stt-benchmark report --service deepgram --errors 5
```

**Sources:** [docs/cli.md:290-315](), [docs/cli.md:630-641]()

## Verification After Updates

After any update operation, verify the changes:

```bash
# Check sample counts
sqlite3 stt_benchmark_data/results.db "
  SELECT 
    (SELECT COUNT(*) FROM samples) as total_samples,
    (SELECT COUNT(*) FROM benchmark_results WHERE service_name='deepgram') as deepgram_results,
    (SELECT COUNT(*) FROM ground_truths) as ground_truths,
    (SELECT COUNT(*) FROM wer_metrics WHERE service_name='deepgram') as deepgram_wer;"

# View summary report
uv run stt-benchmark report

# Check specific service
uv run stt-benchmark report --service deepgram
```

**Sources:** [docs/analysis.md:306-342]()

---

# Page: Analysis & Visualization

# Analysis & Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [scripts/README.md](scripts/README.md)

</details>



This page describes the analysis and visualization capabilities of the STT Benchmark system. It covers the `report` command for generating service comparisons, statistical analysis methods used to aggregate TTFS and WER metrics, and the Pareto frontier plotting tools for visualizing latency vs accuracy trade-offs.

For information about running a complete benchmarking workflow that produces data for analysis, see [Complete Benchmarking Workflow](#6.1). For details on interpreting WER quality tiers and semantic evaluation, see [WER Quality Tiers](#5.3).

---

## Understanding Reports

The `report` command generates three types of output: service comparison tables, detailed service reports with validation summaries, and CSV exports for external analysis.

### Service Comparison Tables

The default `report` command generates a formatted comparison table showing all benchmarked services:

```bash
uv run stt-benchmark report
```

**Output structure:**

| Column | Data Source | Description |
|--------|-------------|-------------|
| `Transcripts` | `benchmark_results` table | Percentage of samples with successful transcriptions |
| `Perfect` | `wer_metrics` table | Percentage of samples with 0% semantic WER |
| `WER Mean` | `wer_metrics` table | Average WER across all samples |
| `Pooled WER` | Calculated | Weighted WER (total errors / total reference words) |
| `TTFS Median` | `benchmark_results` table | Median time from speech end to final transcript |
| `TTFS P95` | `benchmark_results` table | 95th percentile TTFS |
| `TTFS P99` | `benchmark_results` table | 99th percentile TTFS |

The comparison table allows quick identification of services that excel in specific metrics. Services are sorted by pooled WER by default.

**Sources:** [README.md:1-50](), [docs/analysis.md:156-174]()

### Detailed Service Reports

The `--service` flag generates a detailed report for a specific service:

```bash
uv run stt-benchmark report --service deepgram
```

This creates two files in `stt_benchmark_data/`:
- `validation_summary.txt` - Statistics, outliers, and sample analysis
- `validation_full.csv` - Per-sample data with all metrics

**Validation summary contents:**
- Service configuration and sample count
- WER distribution statistics (mean, median, percentiles)
- TTFS distribution statistics
- Duration-based breakdowns (short/medium/long utterances)
- Top error samples with audio references

**CSV export columns:**
- `sample_id` - Audio sample identifier
- `duration` - Audio duration in seconds
- `ground_truth` - Reference transcription
- `transcription` - Service output
- `wer` - Semantic WER percentage
- `ttfb_seconds` - TTFS latency
- `error` - Error message if transcription failed

**Sources:** [docs/analysis.md:176-198](), [README.md:202-210]()

### Error Analysis Mode

The `--errors` flag displays the worst-performing samples:

```bash
uv run stt-benchmark report --service deepgram --errors 10
```

This outputs a table showing:
- Sample ID and duration
- Ground truth text
- Service transcription
- WER percentage
- Error breakdown (substitutions, deletions, insertions)

Error analysis helps identify:
- Systematic transcription failures (e.g., specific accents, background noise)
- Potential ground truth errors requiring correction
- Audio quality issues in specific samples

**Sources:** [docs/analysis.md:187-198]()

---

## Report Generation Data Flow

```mermaid
graph TB
    subgraph "Database Tables"
        SamplesTable["samples table<br/>• sample_id<br/>• duration<br/>• audio_path"]
        BenchmarkTable["benchmark_results table<br/>• sample_id<br/>• service_name<br/>• ttfb_seconds<br/>• transcription<br/>• error"]
        GroundTruthTable["ground_truths table<br/>• sample_id<br/>• text"]
        WERTable["wer_metrics table<br/>• sample_id<br/>• service_name<br/>• wer<br/>• substitutions<br/>• deletions<br/>• insertions"]
    end
    
    subgraph "CLI Commands"
        ReportAll["report command<br/>comparison table"]
        ReportService["report --service<br/>detailed analysis"]
        ReportErrors["report --service --errors<br/>worst samples"]
    end
    
    subgraph "Analysis Components"
        StatCalc["Statistical Aggregation<br/>• Mean/Median/Percentiles<br/>• Pooled WER<br/>• Duration buckets"]
        TableGen["Table Generation<br/>rich library formatting"]
        CSVExport["CSV Writer<br/>validation_full.csv"]
        SummaryWriter["Summary Writer<br/>validation_summary.txt"]
    end
    
    BenchmarkTable --> ReportAll
    WERTable --> ReportAll
    SamplesTable --> ReportAll
    
    ReportAll --> StatCalc
    StatCalc --> TableGen
    TableGen --> ComparisonOutput["Console Output<br/>Service Comparison Table"]
    
    BenchmarkTable --> ReportService
    WERTable --> ReportService
    GroundTruthTable --> ReportService
    SamplesTable --> ReportService
    
    ReportService --> StatCalc
    StatCalc --> CSVExport
    StatCalc --> SummaryWriter
    
    CSVExport --> ValidationCSV["stt_benchmark_data/<br/>validation_full.csv"]
    SummaryWriter --> ValidationSummary["stt_benchmark_data/<br/>validation_summary.txt"]
    
    ReportErrors --> StatCalc
    StatCalc --> TableGen
    TableGen --> ErrorOutput["Console Output<br/>Top Error Samples"]
```

**Sources:** [docs/analysis.md:1-20](), [README.md:186-198]()

---

## Statistical Analysis

The system aggregates per-sample metrics into statistical summaries for service evaluation. Key analyses include pooled WER, TTFS percentiles, and duration-based breakdowns.

### Pooled WER Calculation

**Pooled WER** provides a weighted average that accounts for varying utterance lengths. Unlike mean WER (which averages per-sample WER percentages), pooled WER calculates:

```
Pooled WER = (Total Errors Across All Samples) / (Total Reference Words Across All Samples)
```

**Why pooled WER matters:**
- More stable with small sample sizes
- Gives appropriate weight to longer utterances
- Better represents overall accuracy across diverse audio lengths
- Less sensitive to outliers than mean WER

**Example calculation:**

| Sample | Reference Words | Errors | Sample WER |
|--------|----------------|--------|------------|
| 1 | 50 | 2 | 4.0% |
| 2 | 10 | 1 | 10.0% |
| 3 | 40 | 1 | 2.5% |

- **Mean WER:** (4.0 + 10.0 + 2.5) / 3 = 5.5%
- **Pooled WER:** (2 + 1 + 1) / (50 + 10 + 40) = 4.0%

The pooled WER correctly weights the 50-word sample more heavily than the 10-word sample.

**Sources:** [README.md:36-48](), [docs/analysis.md:238-264]()

### TTFS Percentile Statistics

The system calculates three TTFS percentiles for each service:

| Metric | Calculation | Use Case |
|--------|-------------|----------|
| **TTFS Median** | 50th percentile | Typical latency for most interactions |
| **TTFS P95** | 95th percentile | **Most important** - captures worst 5% of latencies |
| **TTFS P99** | 99th percentile | Extreme worst-case scenarios |

**Why P95 matters most for production:**

The P95 metric is highlighted in reports because even 5% of high-latency interactions can break conversational flow in voice agents. A service with excellent median (250ms) but poor P95 (1500ms) will feel inconsistent to users. The P99 value from benchmarking can be used directly in Pipecat's `ttfs_p99_latency` configuration.

**Sources:** [README.md:22-50](), [docs/analysis.md:238-248]()

### Duration-Based Breakdowns

Detailed service reports (`--service`) include analysis by utterance length:

| Duration Bucket | Range | Analysis Purpose |
|----------------|-------|------------------|
| **Short** | < 3 seconds | Quick responses, commands |
| **Medium** | 3-10 seconds | Typical conversational turns |
| **Long** | > 10 seconds | Extended speech, explanations |

Services may show different TTFS/WER characteristics across duration buckets. For example:
- Some services have consistent TTFS regardless of duration
- Others show increased latency on longer utterances
- WER may improve on longer utterances (more context) or degrade (accumulated errors)

**Sources:** [docs/analysis.md:238-264]()

---

## Statistical Analysis Implementation

```mermaid
graph TB
    subgraph "Input Data Queries"
        QueryWER["SELECT sample_id, service_name,<br/>wer, substitutions, deletions,<br/>insertions, reference_words<br/>FROM wer_metrics"]
        QueryTTFS["SELECT sample_id, service_name,<br/>ttfb_seconds, duration<br/>FROM benchmark_results<br/>WHERE error IS NULL"]
        QuerySamples["SELECT sample_id, duration<br/>FROM samples"]
    end
    
    subgraph "Aggregation Functions"
        CalcPooledWER["Pooled WER:<br/>SUM(sub+del+ins) /<br/>SUM(reference_words)"]
        CalcMeanWER["Mean WER:<br/>AVG(wer)"]
        CalcPerfect["Perfect Transcripts:<br/>COUNT(wer = 0) / COUNT(*)"]
        CalcPercentiles["TTFS Percentiles:<br/>numpy.percentile([50, 95, 99])"]
        CalcMedian["TTFS Median:<br/>numpy.median(ttfb_seconds)"]
        DurationBucket["Duration Bucketing:<br/>< 3s, 3-10s, > 10s"]
    end
    
    subgraph "Output Formats"
        CompTable["Comparison Table<br/>rich.table.Table"]
        StatsDict["Statistics Dictionary<br/>Python dict"]
        CSVRows["CSV Row Generator<br/>per-sample data"]
    end
    
    QueryWER --> CalcPooledWER
    QueryWER --> CalcMeanWER
    QueryWER --> CalcPerfect
    QueryTTFS --> CalcPercentiles
    QueryTTFS --> CalcMedian
    QuerySamples --> DurationBucket
    
    CalcPooledWER --> CompTable
    CalcMeanWER --> CompTable
    CalcPerfect --> CompTable
    CalcPercentiles --> CompTable
    CalcMedian --> CompTable
    
    CalcPooledWER --> StatsDict
    CalcMeanWER --> StatsDict
    CalcPercentiles --> StatsDict
    DurationBucket --> StatsDict
    
    QueryWER --> CSVRows
    QueryTTFS --> CSVRows
    QuerySamples --> CSVRows
    
    CompTable --> ConsoleRender["Console Output<br/>formatted table"]
    StatsDict --> SummaryFile["validation_summary.txt"]
    CSVRows --> CSVFile["validation_full.csv"]
```

**Sources:** [docs/analysis.md:305-343]()

---

## Pareto Frontier Plots

Pareto frontier plots visualize the trade-off between TTFS latency (x-axis) and Semantic WER (y-axis). Services on the Pareto frontier represent optimal choices - no other service offers better latency *and* accuracy simultaneously.

### What Pareto Frontiers Show

The frontier identifies services that are **Pareto efficient** - improving one metric (latency or accuracy) requires accepting worse performance on the other metric. Services not on the frontier are **dominated** by frontier services on both metrics.

**Example interpretation:**

```
Low WER (accurate)
        ↑
        │  ● Service A (frontier)
        │     
        │           ○ Service B (dominated by A and C)
        │
        │                    ● Service C (frontier)
        │                                             
        └──────────────────────────────────────────→ Low TTFS (fast)
```

- **Service A:** Best accuracy, slower latency
- **Service C:** Best latency, lower accuracy  
- **Service B:** Worse than A on accuracy, worse than C on latency (dominated)

**Sources:** [README.md:22-34](), [scripts/README.md:1-62]()

### Generating Plots

The `pareto-frontier-plot.py` script generates scatter plots with Pareto frontier overlays:

```bash
# Plot all services with default settings (median and P95)
python scripts/pareto-frontier-plot.py

# Plot specific services
python scripts/pareto-frontier-plot.py -s deepgram assemblyai soniox

# Plot only P95 latency
python scripts/pareto-frontier-plot.py --latency p95

# Plot multiple latency metrics
python scripts/pareto-frontier-plot.py --latency median p95 p99

# Custom output location
python scripts/pareto-frontier-plot.py -o results/pareto_plot.png

# Display plot interactively
python scripts/pareto-frontier-plot.py --show
```

**CLI Arguments:**

| Flag | Description | Default |
|------|-------------|---------|
| `-o`, `--output` | Output file path or directory | `assets/` |
| `-l`, `--latency` | Latency metrics: `median`, `p95`, `p99` (space-separated) | `median p95` |
| `-s`, `--services` | Services to include (space-separated) | All available |
| `-c`, `--config` | Path to JSON config file | None |
| `--show` | Display plot interactively (matplotlib window) | Off |

When multiple latency metrics are specified, the script generates separate plots (e.g., `stt_pareto_frontier.png` for median, `stt_pareto_frontier_p95.png` for P95).

**Sources:** [scripts/README.md:1-35]()

### Plot Output Files

Default output structure when using `-o assets/`:

| Latency Metric | Filename |
|----------------|----------|
| Median | `assets/stt_pareto_frontier.png` |
| P95 | `assets/stt_pareto_frontier_p95.png` |
| P99 | `assets/stt_pareto_frontier_p99.png` |

If `-o` specifies a file path (e.g., `-o my_plot.png`), that exact filename is used for a single plot.

**Sources:** [scripts/README.md:23-35](), [README.md:22-34]()

---

## Plot Configuration

The `plot-config.json` file provides repeatable plot generation with stored settings. CLI arguments always override config file values.

### Configuration File Structure

```json
{
  "services": ["deepgram", "assemblyai", "soniox"],
  "display_names": {
    "deepgram": "Deepgram",
    "assemblyai": "AssemblyAI",
    "soniox": "Soniox"
  },
  "latency": ["median", "p95"],
  "output": "assets/",
  "show": false
}
```

**Configuration Keys:**

| Key | Type | Description |
|-----|------|-------------|
| `services` | List of strings | Service identifiers to include in plots |
| `display_names` | Dictionary | Maps service identifiers to human-readable labels for plot legends |
| `latency` | String or list | Latency metrics to plot: `"p95"` or `["median", "p95", "p99"]` |
| `output` | String | Output file path or directory |
| `show` | Boolean | Display plot interactively (matplotlib window) |

All keys are optional. Omitted keys fall back to script defaults (all services, median+P95 latency, `assets/` output, no interactive display).

**Sources:** [scripts/README.md:36-62]()

### Using Config Files with CLI Overrides

Config files enable consistent plot generation while allowing ad-hoc customization:

```bash
# Use config file defaults
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json

# Override latency metric from config
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json --latency p99

# Override output location from config
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json -o custom_plots/

# Override services from config
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json -s deepgram openai
```

**Precedence order:**
1. CLI arguments (highest priority)
2. Config file values
3. Script defaults (lowest priority)

This design supports version-controlled plot configurations while maintaining CLI flexibility for one-off variations.

**Sources:** [scripts/README.md:20-35]()

---

## Pareto Plot Generation Pipeline

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLIArgs["CLI Arguments<br/>-s, -l, -o, --show"]
        ConfigFile["plot-config.json<br/>services, latency,<br/>display_names"]
        Defaults["Script Defaults<br/>median+p95,<br/>all services"]
    end
    
    subgraph "Database Queries"
        QueryPooledWER["Query Pooled WER:<br/>SELECT service_name,<br/>SUM(errors)/SUM(ref_words)<br/>FROM wer_metrics<br/>GROUP BY service_name"]
        QueryTTFS["Query TTFS Percentiles:<br/>SELECT service_name,<br/>PERCENTILE(ttfb_seconds)<br/>FROM benchmark_results<br/>WHERE error IS NULL"]
    end
    
    subgraph "Plot Generation"
        DataPoints["Create Scatter Points:<br/>(TTFS, WER) tuples<br/>per service"]
        ParetoCalc["Calculate Pareto Frontier:<br/>Find non-dominated services"]
        ParetoLine["Draw Frontier Line:<br/>Connect frontier services<br/>in sorted order"]
        Labels["Add Service Labels:<br/>Use display_names from config"]
    end
    
    subgraph "Output Files"
        MedianPlot["stt_pareto_frontier.png<br/>Median TTFS vs WER"]
        P95Plot["stt_pareto_frontier_p95.png<br/>P95 TTFS vs WER"]
        P99Plot["stt_pareto_frontier_p99.png<br/>P99 TTFS vs WER"]
    end
    
    CLIArgs -->|Highest priority| MergeConfig["Merge Configuration<br/>CLI > Config > Defaults"]
    ConfigFile -->|Medium priority| MergeConfig
    Defaults -->|Lowest priority| MergeConfig
    
    MergeConfig --> QueryPooledWER
    MergeConfig --> QueryTTFS
    
    QueryPooledWER --> DataPoints
    QueryTTFS --> DataPoints
    
    DataPoints --> ParetoCalc
    ParetoCalc --> ParetoLine
    MergeConfig --> Labels
    
    ParetoLine --> PlotRender["Render Plot<br/>matplotlib"]
    Labels --> PlotRender
    
    PlotRender -->|If 'median' in latency| MedianPlot
    PlotRender -->|If 'p95' in latency| P95Plot
    PlotRender -->|If 'p99' in latency| P99Plot
    
    PlotRender -.->|If --show| Interactive["Interactive Display<br/>matplotlib.pyplot.show()"]
```

**Sources:** [scripts/README.md:1-62]()

---

## Interpreting Analysis Results

### Key Interpretation Guidelines

**TTFS Latency Ranges:**

| TTFS Range | Assessment | Use Case |
|------------|------------|----------|
| < 300ms | Excellent | Real-time conversational agents |
| 300-500ms | Good | Most voice applications |
| 500-800ms | Fair | Acceptable for non-real-time use |
| > 800ms | Poor | May disrupt conversational flow |

**Semantic WER Ranges:**

| WER Range | Assessment | Implications |
|-----------|------------|--------------|
| < 3% | Excellent | Minimal impact on downstream LLM |
| 3-5% | Good | Occasional errors, usually recoverable |
| 5-10% | Fair | Noticeable accuracy issues |
| > 10% | Poor | Significant transcription problems |

**Comparing Mean vs Pooled WER:**
- **High mean, low pooled:** Outlier samples with very high WER skew the average
- **Low mean, high pooled:** Errors concentrated in long utterances (weighted heavily)
- **Similar values:** Consistent accuracy across utterance lengths

**Sample Count Requirements:**
- **< 50 samples:** Insufficient for statistical significance
- **100+ samples:** Adequate for service comparison
- **500+ samples:** Recommended for production decision-making
- **1000+ samples:** High confidence in percentile metrics

**Sources:** [docs/analysis.md:238-264]()

---

# Page: Understanding Reports

# Understanding Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



This page explains the report outputs generated by the `stt-benchmark report` command, including comparison tables, detailed service reports, and validation exports. For information about the statistical calculations underlying these reports, see [Statistical Analysis](#7.2). For generating Pareto frontier visualizations, see [Pareto Frontier Plots](#7.3).

## Report Types Overview

The `stt-benchmark report` command generates two distinct types of output depending on whether the `--service` flag is specified:

| Report Type | Command | Output Format | Use Case |
|-------------|---------|---------------|----------|
| **Comparison Table** | `uv run stt-benchmark report` | Terminal table (stdout) | Compare multiple services at a glance |
| **Detailed Service Report** | `uv run stt-benchmark report --service <name>` | Files: `validation_summary.txt`, `validation_full.csv` | Deep-dive analysis of a single service |

Both report types query the same underlying database tables but present the data differently for different analytical needs.

**Sources:** [docs/cli.md:369-423](), [README.md:6-50]()

---

## Report Generation Flow

The following diagram shows how the `report` command generates outputs from database tables:

```mermaid
graph TB
    subgraph "CLI Entry Point"
        ReportCmd["report command<br/>cli/commands.py"]
    end
    
    subgraph "Database Tables"
        Samples["samples table<br/>• sample_id<br/>• audio_duration_seconds<br/>• dataset_index"]
        BenchmarkResults["benchmark_results table<br/>• service_name<br/>• ttfb_seconds<br/>• transcription<br/>• error"]
        GroundTruths["ground_truths table<br/>• normalized_text<br/>• original_text"]
        WERMetrics["wer_metrics table<br/>• wer<br/>• substitutions<br/>• deletions<br/>• insertions<br/>• reference_words"]
    end
    
    subgraph "Analysis Module"
        QueryEngine["Database query layer<br/>storage/database.py"]
        StatsCalculator["Statistics aggregation<br/>analysis/statistics.py"]
        ReportFormatter["Report formatting<br/>analysis/reports.py"]
    end
    
    subgraph "Report Outputs"
        ComparisonTable["Comparison Table<br/>Terminal stdout<br/>Rich table format"]
        ValidationSummary["validation_summary.txt<br/>Statistics & outliers"]
        ValidationCSV["validation_full.csv<br/>Per-sample details"]
    end
    
    ReportCmd -->|"--service omitted"| ComparisonTable
    ReportCmd -->|"--service=deepgram"| ValidationSummary
    ReportCmd -->|"--service=deepgram"| ValidationCSV
    
    ReportCmd --> QueryEngine
    
    QueryEngine --> Samples
    QueryEngine --> BenchmarkResults
    QueryEngine --> GroundTruths
    QueryEngine --> WERMetrics
    
    Samples --> StatsCalculator
    BenchmarkResults --> StatsCalculator
    WERMetrics --> StatsCalculator
    
    StatsCalculator --> ReportFormatter
    
    ReportFormatter --> ComparisonTable
    ReportFormatter --> ValidationSummary
    ReportFormatter --> ValidationCSV
```

**Sources:** [docs/cli.md:369-423](), [README.md:201-220]()

---

## Understanding Comparison Tables

The comparison table is the default output when running `uv run stt-benchmark report` without the `--service` flag. It displays aggregate metrics for all services that have benchmark results in the database.

### Example Output

```
                                        Service Comparison
┏━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┓
┃ Service    ┃        Transcripts ┃ Perfect ┃ WER Mean ┃ Pooled WER ┃ TTFS Median ┃ TTFS P95 ┃ TTFS P99 ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━┩
│ assemblyai │ 998/1000 (99.8%)   │   66.8% │    3.49% │      3.49% │       256ms │    362ms │    417ms │
│ deepgram   │ 998/1000 (99.8%)   │   76.5% │    1.71% │      1.62% │       247ms │    298ms │    326ms │
│ elevenlabs │ 997/1000 (99.7%)   │   81.3% │    3.16% │      3.12% │       281ms │    348ms │    407ms │
│ soniox     │ 998/1000 (99.8%)   │   84.1% │    1.25% │      1.29% │       249ms │    281ms │    310ms │
└────────────┴────────────────────┴─────────┴──────────┴────────────┴─────────────┴──────────┴──────────┘
```

**Sources:** [README.md:6-50](), [docs/cli.md:408-423]()

### Column Definitions

| Column | Calculation | Interpretation |
|--------|-------------|----------------|
| **Service** | `service_name` from database | STT provider being benchmarked |
| **Transcripts** | `COUNT(transcription) / COUNT(*)` from `benchmark_results` | Success rate - percentage of samples where STT returned a transcript (excludes errors/timeouts) |
| **Perfect** | `COUNT(wer = 0) / COUNT(*)` from `wer_metrics` | Percentage of samples with zero semantic errors |
| **WER Mean** | `AVG(wer)` from `wer_metrics` | Average WER across all samples (can be skewed by outliers) |
| **Pooled WER** | `SUM(substitutions + deletions + insertions) / SUM(reference_words)` | Weighted WER giving more weight to longer utterances (more stable metric) |
| **TTFS Median** | `PERCENTILE(ttfb_seconds, 0.5)` from `benchmark_results` | Typical latency - 50% of samples complete faster than this |
| **TTFS P95** | `PERCENTILE(ttfb_seconds, 0.95)` from `benchmark_results` | Worst-case latency - 95% of samples complete faster than this |
| **TTFS P99** | `PERCENTILE(ttfb_seconds, 0.99)` from `benchmark_results` | Extreme worst-case - 99% of samples complete faster than this |

**Key Insights:**

- **Transcripts < 100%** indicates service reliability issues (network errors, timeouts, service failures)
- **Perfect %** is the most stringent accuracy metric - only counts flawless transcriptions
- **Pooled WER vs Mean WER** divergence suggests outliers or length-dependent performance
- **P95/P99 TTFS** matter more than median for production voice agents - even occasional high latency breaks conversational flow

**Sources:** [README.md:36-50](), [docs/analysis.md:238-264]()

---

## Understanding Detailed Service Reports

When you run `uv run stt-benchmark report --service <name>`, two files are generated in the output directory (default: `stt_benchmark_data/`):

```mermaid
graph LR
    ReportCmd["report --service deepgram"]
    
    subgraph "Output Files"
        Summary["validation_summary.txt<br/>• Statistics overview<br/>• Distribution analysis<br/>• Outlier identification<br/>• WER breakdowns"]
        
        CSV["validation_full.csv<br/>• Per-sample details<br/>• All metrics<br/>• Ground truth<br/>• Transcriptions"]
    end
    
    ReportCmd --> Summary
    ReportCmd --> CSV
```

**Sources:** [docs/cli.md:419-423](), [docs/analysis.md:176-186]()

### validation_summary.txt

This text file contains statistical summaries and outlier analysis. It typically includes:

**Structure:**
1. **Overall Statistics**
   - Total samples, success rate, error count
   - WER statistics (mean, median, pooled)
   - TTFS statistics (median, P95, P99)

2. **Distribution Analysis**
   - WER percentile breakdown (P25, P50, P75, P90, P95, P99)
   - TTFS percentile breakdown
   - Duration-based segmentation (if samples vary in length)

3. **Outlier Identification**
   - Samples with WER > 20% (major errors)
   - Samples with TTFS > 2x P95 (latency outliers)
   - Error patterns (if `--errors N` flag used)

**Use Cases:**
- Quick health check of service performance
- Identifying systematic issues (all long samples fail, specific accent patterns)
- Finding edge cases for further investigation

**Sources:** [docs/cli.md:419-423](), [docs/analysis.md:176-186]()

### validation_full.csv

This CSV contains one row per sample with complete metrics. The file structure maps directly to database queries joining multiple tables:

```mermaid
graph TB
    subgraph "Database JOIN Query"
        SamplesTable["samples<br/>sample_id, duration"]
        BenchmarkTable["benchmark_results<br/>transcription, ttfb_seconds"]
        GTTable["ground_truths<br/>normalized_text"]
        WERTable["wer_metrics<br/>wer, substitutions, deletions, insertions"]
    end
    
    subgraph "CSV Columns"
        CoreCols["• sample_id<br/>• audio_duration_seconds<br/>• dataset_index"]
        TranscriptCols["• transcription<br/>• ground_truth<br/>• normalized_reference<br/>• normalized_hypothesis"]
        MetricCols["• wer<br/>• substitutions<br/>• deletions<br/>• insertions<br/>• reference_words<br/>• ttfb_seconds"]
    end
    
    SamplesTable -->|JOIN| CoreCols
    BenchmarkTable -->|JOIN| TranscriptCols
    GTTable -->|JOIN| TranscriptCols
    WERTable -->|JOIN| MetricCols
    BenchmarkTable -->|JOIN| MetricCols
```

**CSV Field Reference:**

| Field | Source Table | Description |
|-------|--------------|-------------|
| `sample_id` | `samples.sample_id` | Unique identifier for the audio sample |
| `dataset_index` | `samples.dataset_index` | Index in source HuggingFace dataset |
| `audio_duration_seconds` | `samples.audio_duration_seconds` | Length of audio file |
| `ground_truth` | `ground_truths.original_text` | Original reference transcription (before normalization) |
| `transcription` | `benchmark_results.transcription` | Raw STT output (before normalization) |
| `normalized_reference` | `ground_truths.normalized_text` | Ground truth after normalization for WER calculation |
| `normalized_hypothesis` | `wer_metrics.normalized_hypothesis` | STT output after normalization for WER calculation |
| `wer` | `wer_metrics.wer` | Word Error Rate as percentage (0.0 to 100.0+) |
| `substitutions` | `wer_metrics.substitutions` | Count of word substitutions |
| `deletions` | `wer_metrics.deletions` | Count of word deletions |
| `insertions` | `wer_metrics.insertions` | Count of word insertions |
| `reference_words` | `wer_metrics.reference_words` | Total words in normalized reference |
| `ttfb_seconds` | `benchmark_results.ttfb_seconds` | Time To Final Segment (TTFS latency) |

**Use Cases:**
- Import into spreadsheet software for custom analysis
- Filter samples by duration, WER, or latency
- Compare ground truth vs transcription for specific samples
- Generate custom visualizations
- Share with service providers for verification

**Sources:** [docs/cli.md:419-423](), [docs/analysis.md:176-186](), [docs/cli.md:472-489]()

---

## Worst Samples Analysis

The `--errors N` flag displays the N samples with highest WER, useful for identifying problematic patterns:

```bash
uv run stt-benchmark report --service deepgram --errors 10
```

**Output Format:**

```
Top 10 Samples with Highest WER:

Sample: f3464b75-8a2c-4d5a-9e1b-2c8f7a3b4e5f
  WER: 45.2%
  Duration: 8.3s
  Ground Truth: "Can you resume playing the music from earlier?"
  Transcription: "Can you assume plane the music from earlier?"
  Errors: 2 substitutions (resume→assume, playing→plane)
  TTFS: 312ms

Sample: a7b2c3d4-1234-5678-9abc-def012345678
  WER: 38.7%
  ...
```

**Common Error Patterns to Investigate:**

| Pattern | Possible Cause | Investigation Strategy |
|---------|----------------|------------------------|
| All errors have duration > 10s | Service struggles with long audio | Check TTFS correlation with duration |
| Errors clustered by speaker | Accent or speech pattern issues | Listen to audio samples, check diversity |
| Same words consistently misrecognized | Vocabulary/domain limitations | Compare across services to validate ground truth |
| High WER but low TTFS | Service prioritizes speed over accuracy | Review service configuration settings |
| Low WER but high variance | Inconsistent performance | Check P95/P99 latency spread |

**Sources:** [docs/cli.md:383-397](), [docs/analysis.md:186-198]()

---

## Report Storage Locations

Reports are written to the output directory specified by `--output` (default: `stt_benchmark_data/`):

```
stt_benchmark_data/
├── audio/                      # Audio files (referenced but not in reports)
├── results.db                  # Main database (source of all report data)
├── test_results.db             # Test database (if --test flag used)
├── validation_summary.txt      # Generated by: report --service <name>
├── validation_full.csv         # Generated by: report --service <name>
└── ground_truth_runs/          # Not used by reports
```

**Database Selection:**

The report command queries different databases based on the `--test` flag:

| Flag | Database File | Use Case |
|------|---------------|----------|
| (none) | `results.db` | Production benchmark data |
| `--test` | `test_results.db` | Test runs without affecting production |

**Important:** If you run `uv run stt-benchmark report --test` but have not imported ground truth to the test database, the WER columns will be empty/null. See [Test vs Production Databases](#6.3) for the complete workflow.

**Sources:** [README.md:201-220](), [docs/cli.md:519-527]()

---

## Using Reports for Analysis Workflows

Reports support different analytical workflows:

### Quick Service Comparison

```bash
# Compare all services at a glance
uv run stt-benchmark report

# Identify best service for your latency/accuracy requirements
# Services on Pareto frontier = optimal tradeoffs
```

### Deep-Dive Service Analysis

```bash
# Generate detailed reports
uv run stt-benchmark report --service deepgram --output ./reports/deepgram

# Analyze validation_summary.txt for outliers
# Open validation_full.csv in spreadsheet for custom analysis
```

### Debugging Problematic Samples

```bash
# Find worst 20 samples
uv run stt-benchmark report --service deepgram --errors 20

# For each sample_id, you can:
# 1. Play audio: ls stt_benchmark_data/audio/<sample_id>*
# 2. Check ground truth: sqlite3 results.db "SELECT * FROM ground_truths WHERE sample_id='...'"
# 3. Review semantic traces: sqlite3 results.db "SELECT * FROM semantic_wer_traces WHERE sample_id='...'"
```

### Provider Verification Workflow

```bash
# Generate detailed report
uv run stt-benchmark report --service provider_name

# Export data package for provider
uv run stt-benchmark export --service provider_name

# Share validation_full.csv + export package
# Provider can verify transcriptions and recalculate WER independently
```

**Sources:** [docs/analysis.md:1-397](), [docs/cli.md:425-500]()

---

## Report Generation Code Flow

For developers or advanced users wanting to understand the implementation:

```mermaid
graph TB
    subgraph "CLI Layer"
        CLIReport["cli/commands.py<br/>report_command()"]
    end
    
    subgraph "Report Logic"
        CheckService{"--service<br/>provided?"}
        
        ComparisonLogic["analysis/reports.py<br/>generate_comparison_table()"]
        DetailedLogic["analysis/reports.py<br/>generate_detailed_report()"]
    end
    
    subgraph "Data Layer"
        DBQuery["storage/database.py<br/>query methods:<br/>• get_benchmark_results()<br/>• get_wer_metrics()<br/>• get_samples()"]
        
        StatsCalc["analysis/statistics.py<br/>• calculate_percentiles()<br/>• calculate_pooled_wer()<br/>• aggregate_by_service()"]
    end
    
    subgraph "Formatting"
        RichTable["rich.Table<br/>Terminal output"]
        FileWriter["File I/O<br/>write to txt/csv"]
    end
    
    CLIReport --> CheckService
    CheckService -->|No| ComparisonLogic
    CheckService -->|Yes| DetailedLogic
    
    ComparisonLogic --> DBQuery
    DetailedLogic --> DBQuery
    
    DBQuery --> StatsCalc
    
    StatsCalc --> ComparisonLogic
    StatsCalc --> DetailedLogic
    
    ComparisonLogic --> RichTable
    DetailedLogic --> FileWriter
```

**Key Code References:**
- CLI entry point: [cli/commands.py]() - handles argument parsing and database selection
- Report generation: [analysis/reports.py]() - formatting logic for comparison tables and detailed reports
- Database queries: [storage/database.py]() - SQL queries joining tables for complete metrics
- Statistical calculations: [analysis/statistics.py]() - percentile calculations, pooled WER, aggregation

**Sources:** Inferred from architecture diagrams and CLI documentation

---

# Page: Statistical Analysis

# Statistical Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [src/stt_benchmark/analysis/statistics.py](src/stt_benchmark/analysis/statistics.py)

</details>



This page documents the statistical analysis methods used to aggregate and analyze benchmark results. The system computes TTFS percentiles, WER statistics, and duration-based breakdowns to provide comprehensive service performance metrics.

For information about generating reports and visualizing results, see [Understanding Reports](#7.1). For information about the Pareto frontier analysis, see [Pareto Frontier Plots](#7.3).

---

## Statistical Metrics Overview

The benchmark system computes two categories of statistics: **TTFS latency metrics** and **WER accuracy metrics**. These are aggregated across all samples for each service to provide reliable performance indicators.

| Metric Category | Key Statistics | Primary Use Case |
|----------------|----------------|------------------|
| **TTFS Latency** | Median, P90, P95, P99 | Production latency planning |
| **WER Accuracy** | Mean WER, Pooled WER, Perfect % | Service accuracy comparison |
| **Duration Breakdown** | TTFS by audio length buckets | Understanding latency scaling |
| **Error Tracking** | Success rate, error count | Service reliability assessment |

All statistical computations are performed by [`compute_statistics()`](src/stt_benchmark/analysis/statistics.py:8-76) in the statistics module.

**Sources:** [src/stt_benchmark/analysis/statistics.py:1-189](), [README.md:36-51]()

---

## TTFS Latency Statistics

### Percentile-Based Metrics

TTFS (Time To Final Segment) latency is analyzed using percentile-based statistics rather than simple averages. This approach is critical for production systems because it reveals tail latency behavior.

```mermaid
graph TB
    subgraph Input["Raw Benchmark Results"]
        Results["benchmark_results table<br/>ttfb_seconds per sample"]
    end
    
    subgraph Computation["compute_statistics()"]
        Filter["Filter successful results<br/>error IS NULL<br/>ttfb_seconds IS NOT NULL"]
        Extract["Extract ttfb_values list"]
        Sort["Sort values ascending"]
        
        CalcBasic["Calculate basic stats:<br/>mean, median, stdev"]
        CalcPercentiles["Calculate percentiles:<br/>P50, P90, P95, P99"]
        CalcDuration["Calculate by duration buckets"]
    end
    
    subgraph Output["AggregateStatistics"]
        Mean["ttfb_mean"]
        Median["ttfb_median (P50)"]
        P90["ttfb_p90"]
        P95["ttfb_p95"]
        P99["ttfb_p99"]
        StdDev["ttfb_std"]
        MinMax["ttfb_min / ttfb_max"]
        ByDuration["ttfb_by_duration dict"]
    end
    
    Results --> Filter
    Filter --> Extract
    Extract --> Sort
    Sort --> CalcBasic
    Sort --> CalcPercentiles
    Filter --> CalcDuration
    
    CalcBasic --> Mean
    CalcBasic --> StdDev
    CalcBasic --> MinMax
    CalcPercentiles --> Median
    CalcPercentiles --> P90
    CalcPercentiles --> P95
    CalcPercentiles --> P99
    CalcDuration --> ByDuration
```

**Diagram: TTFS Statistical Computation Pipeline**

**Sources:** [src/stt_benchmark/analysis/statistics.py:8-76](), [src/stt_benchmark/analysis/statistics.py:78-103]()

### Percentile Calculation Method

The system uses linear interpolation for percentile calculation, implemented in [`_percentile()`](src/stt_benchmark/analysis/statistics.py:78-103):

```
k = (p / 100) * (n - 1)
f = floor(k)
c = f + 1

percentile_value = values[f] + (k - f) * (values[c] - values[f])
```

This method provides smooth percentile estimates even with small sample sizes. For example, with 100 samples, P95 is calculated between the 94th and 95th sorted values.

**Sources:** [src/stt_benchmark/analysis/statistics.py:78-103]()

### Why Each TTFS Metric Matters

| Metric | Interpretation | Production Use |
|--------|---------------|----------------|
| **Median (P50)** | Typical latency for half of requests | User experience baseline |
| **P90** | 90% of requests faster than this | General SLA target |
| **P95** | 95% of requests faster than this | **Most important for voice agents** |
| **P99** | 99% of requests faster than this | Used in Pipecat `ttfs_p99_latency` config |
| **Mean** | Average latency | Statistical comparison only |
| **StdDev** | Latency variability | Consistency indicator |

The README explicitly notes that **P95 latency matters more than median for production voice agents** because even 5% of high-latency interactions can break conversational flow. Services with good median but poor P95 indicate inconsistent performance.

**Sources:** [README.md:34-35](), [README.md:36-51]()

---

## WER Accuracy Statistics

### Mean WER vs Pooled WER

The system computes two different WER aggregation methods, each revealing different aspects of accuracy:

```mermaid
graph LR
    subgraph Samples["Per-Sample WER Data"]
        S1["Sample 1:<br/>5 reference words<br/>2 errors<br/>WER = 40%"]
        S2["Sample 2:<br/>20 reference words<br/>1 error<br/>WER = 5%"]
        S3["Sample 3:<br/>15 reference words<br/>0 errors<br/>WER = 0%"]
    end
    
    subgraph MeanWER["Mean WER Calculation"]
        AvgCalc["Average of WER percentages<br/>(40% + 5% + 0%) / 3"]
        MeanResult["Mean WER = 15%"]
    end
    
    subgraph PooledWER["Pooled WER Calculation"]
        TotalErrors["Total errors = 2 + 1 + 0 = 3"]
        TotalWords["Total reference words = 5 + 20 + 15 = 40"]
        PooledCalc["Pooled WER = 3 / 40"]
        PooledResult["Pooled WER = 7.5%"]
    end
    
    S1 --> AvgCalc
    S2 --> AvgCalc
    S3 --> AvgCalc
    AvgCalc --> MeanResult
    
    S1 --> TotalErrors
    S2 --> TotalErrors
    S3 --> TotalErrors
    S1 --> TotalWords
    S2 --> TotalWords
    S3 --> TotalWords
    TotalErrors --> PooledCalc
    TotalWords --> PooledCalc
    PooledCalc --> PooledResult
```

**Diagram: Mean WER vs Pooled WER Calculation Example**

**Key Differences:**

| Aspect | Mean WER | Pooled WER |
|--------|----------|------------|
| **Formula** | `Σ(individual WER) / num_samples` | `Σ(all errors) / Σ(all reference words)` |
| **Weight** | Equal weight per sample | Weight proportional to utterance length |
| **Sensitivity** | Heavily influenced by short utterances with errors | More robust with small sample sizes |
| **Use Case** | Per-sample quality distribution | Aggregate accuracy assessment |
| **Example** | Short sample with 1 error = 100% WER | Same error contributes proportionally to total |

**When to use each:**
- **Mean WER**: Shows the distribution of sample-level quality. High mean with low pooled WER indicates a few very bad samples.
- **Pooled WER**: Better for comparing overall service accuracy, especially with small sample counts (< 500), as noted in the analysis documentation.

**Sources:** [README.md:9-20](), [docs/analysis.md:260-262]()

### Perfect Transcription Rate

The system tracks samples with **zero semantic errors** (0% WER) separately. This metric indicates the percentage of samples where the STT service produced a perfect transcription according to semantic WER criteria.

In the results table, this appears as the "Perfect" column, calculated as:

```
Perfect % = (samples with WER = 0) / (total successful transcriptions)
```

Services with higher perfect rates (> 80%) demonstrate consistent accuracy on typical conversational speech.

**Sources:** [README.md:9-20](), [README.md:41]()

### Transcript Success Rate

Before computing WER statistics, the system tracks what percentage of samples successfully returned a transcription:

```
Transcripts = successful_transcriptions / total_samples
```

This metric appears in the results table as "Transcripts" (e.g., "997/1000 (99.7%)"). Rates below 99% may indicate service reliability issues or incompatibility with certain audio characteristics.

**Sources:** [README.md:9-20](), [README.md:40]()

---

## Duration-Based TTFS Analysis

### Audio Duration Bucketing

The system breaks down TTFS latency by audio duration to reveal how services scale with longer utterances. This is computed by [`_compute_ttfb_by_duration()`](src/stt_benchmark/analysis/statistics.py:105-139).

```mermaid
graph TB
    subgraph Buckets["Duration Buckets"]
        B1["0-2s bucket"]
        B2["2-5s bucket"]
        B3["5-10s bucket"]
        B4["10s+ bucket"]
    end
    
    subgraph Samples["Sample Results"]
        S1["Sample: 1.5s audio<br/>TTFS: 250ms"]
        S2["Sample: 3.0s audio<br/>TTFS: 320ms"]
        S3["Sample: 7.2s audio<br/>TTFS: 450ms"]
        S4["Sample: 12.0s audio<br/>TTFS: 680ms"]
    end
    
    subgraph Stats["Mean TTFS per Bucket"]
        M1["0-2s: 250ms"]
        M2["2-5s: 320ms"]
        M3["5-10s: 450ms"]
        M4["10s+: 680ms"]
    end
    
    S1 -->|"duration < 2"| B1
    S2 -->|"2 <= duration < 5"| B2
    S3 -->|"5 <= duration < 10"| B3
    S4 -->|"duration >= 10"| B4
    
    B1 --> M1
    B2 --> M2
    B3 --> M3
    B4 --> M4
```

**Diagram: Duration Bucket Assignment and Aggregation**

**Sources:** [src/stt_benchmark/analysis/statistics.py:105-139]()

### Bucket Logic

The bucketing logic from [statistics.py:122-133]():

```python
if duration < 2:
    buckets["0-2s"].append(ttfb)
elif duration < 5:
    buckets["2-5s"].append(ttfb)
elif duration < 10:
    buckets["5-10s"].append(ttfb)
else:
    buckets["10s+"].append(ttfb)
```

Only non-empty buckets are included in the final statistics. The mean TTFS is calculated for each bucket independently.

**Sources:** [src/stt_benchmark/analysis/statistics.py:122-133]()

### Interpreting Duration Breakdown

The duration breakdown reveals how latency scales with audio length:

| Pattern | Interpretation | Example Services |
|---------|----------------|------------------|
| **Linear scaling** | TTFS increases proportionally with duration | Expected for most services |
| **Flat latency** | TTFS stays constant across durations | Indicates efficient streaming |
| **Exponential growth** | TTFS grows faster than duration | May indicate buffering issues |
| **Missing buckets** | No samples in certain duration ranges | Dataset composition artifact |

This breakdown appears in the detailed service reports generated by `stt-benchmark report --service <name>` as the "By Audio Duration" section.

**Sources:** [src/stt_benchmark/analysis/statistics.py:177-181]()

---

## Statistical Computation Data Flow

```mermaid
graph TB
    subgraph Database["results.db"]
        BR["benchmark_results table"]
        WM["wer_metrics table"]
    end
    
    subgraph StatsModule["statistics.py"]
        CompStats["compute_statistics()<br/>Main aggregation function"]
        
        FilterSuccess["Filter successful:<br/>error IS NULL<br/>ttfb_seconds IS NOT NULL"]
        
        ExtractTTFB["Extract ttfb_values list"]
        CalcMean["statistics.mean()"]
        CalcMedian["statistics.median()"]
        CalcStdev["statistics.stdev()"]
        CalcPerc["_percentile() helper<br/>Linear interpolation"]
        CalcDuration["_compute_ttfb_by_duration()<br/>Bucket by audio length"]
        
        BuildStats["Build AggregateStatistics<br/>dataclass"]
    end
    
    subgraph Output["Report Generation"]
        FormatTable["format_statistics_table()"]
        ReportCmd["report command CLI"]
    end
    
    BR --> CompStats
    CompStats --> FilterSuccess
    FilterSuccess --> ExtractTTFB
    
    ExtractTTFB --> CalcMean
    ExtractTTFB --> CalcMedian
    ExtractTTFB --> CalcStdev
    ExtractTTFB --> CalcPerc
    FilterSuccess --> CalcDuration
    
    CalcMean --> BuildStats
    CalcMedian --> BuildStats
    CalcStdev --> BuildStats
    CalcPerc --> BuildStats
    CalcDuration --> BuildStats
    
    BuildStats --> FormatTable
    BuildStats --> ReportCmd
    
    WM -.->|"WER data joined<br/>in report logic"| ReportCmd
```

**Diagram: Statistical Analysis Data Flow from Database to Reports**

**Sources:** [src/stt_benchmark/analysis/statistics.py:8-76](), [src/stt_benchmark/analysis/statistics.py:142-188]()

### Error Handling in Statistics

The `compute_statistics()` function handles several edge cases:

1. **No results**: Returns `None` if the results list is empty
2. **All errors**: Returns statistics with `num_errors` but no TTFS metrics if all samples failed
3. **Single sample**: Sets `ttfb_std = 0.0` to avoid division by zero in stdev calculation
4. **Empty buckets**: Excludes duration buckets with no samples from the output dictionary

**Sources:** [src/stt_benchmark/analysis/statistics.py:23-50](), [src/stt_benchmark/analysis/statistics.py:135-139]()

---

## Statistical Significance and Sample Size

### Minimum Sample Requirements

| Metric | Recommended Minimum Samples | Rationale |
|--------|---------------------------|-----------|
| **Median TTFS** | 50+ | Stable central tendency |
| **P95 TTFS** | 100+ | Reliable tail latency estimate |
| **P99 TTFS** | 200+ | Sufficient samples in tail |
| **Mean WER** | 100+ | Overcome per-sample variance |
| **Pooled WER** | 50+ | More robust to sample size |

The analysis documentation recommends 100+ samples for initial testing and 500+ samples for statistically meaningful results.

**Sources:** [docs/analysis.md:42-44](), [docs/analysis.md:260-263]()

### Variance and Outliers

High standard deviation (`ttfb_std`) relative to mean indicates inconsistent performance. The relationship between mean and median reveals outlier impact:

- **Mean ≈ Median**: Symmetric distribution, few outliers
- **Mean > Median**: Right-skewed distribution, high-latency outliers present
- **Mean < Median**: Left-skewed distribution (rare for latency)

Similarly for WER:
- **Mean WER > Pooled WER**: Some samples have disproportionately high error rates
- **Mean WER ≈ Pooled WER**: Consistent error distribution across sample lengths

**Sources:** [src/stt_benchmark/analysis/statistics.py:56-70](), [docs/analysis.md:260]()

---

## Statistics Output Format

### Text Table Format

The [`format_statistics_table()`](src/stt_benchmark/analysis/statistics.py:142-188) function produces human-readable output:

```
================================================================================
STT TTFB Benchmark Results
================================================================================

Service: deepgram
----------------------------------------
  Samples: 1000 (2 errors)
  TTFB (seconds):
    Mean:   0.267
    Median: 0.257
    Std:    0.045
    Min:    0.198
    Max:    0.386
    P90:    0.298
    P95:    0.309
    P99:    0.386
  By Audio Duration:
    0-2s: 0.230s
    2-5s: 0.255s
    5-10s: 0.310s
    10s+: 0.425s
```

This format is used when displaying TTFS-only statistics. For combined TTFS and WER reports, the report command uses a different table format.

**Sources:** [src/stt_benchmark/analysis/statistics.py:142-188]()

### AggregateStatistics Model

All statistics are returned as an `AggregateStatistics` dataclass containing:

| Field | Type | Description |
|-------|------|-------------|
| `service_name` | `ServiceName` | STT service identifier |
| `model_name` | `str` | Model name (if applicable) |
| `num_samples` | `int` | Total samples processed |
| `num_errors` | `int` | Failed samples |
| `ttfb_mean` | `float \| None` | Mean TTFS |
| `ttfb_median` | `float \| None` | Median TTFS (P50) |
| `ttfb_std` | `float \| None` | Standard deviation |
| `ttfb_min` | `float \| None` | Minimum TTFS |
| `ttfb_max` | `float \| None` | Maximum TTFS |
| `ttfb_p50` | `float \| None` | 50th percentile |
| `ttfb_p90` | `float \| None` | 90th percentile |
| `ttfb_p95` | `float \| None` | 95th percentile |
| `ttfb_p99` | `float \| None` | 99th percentile |
| `ttfb_by_duration` | `dict[str, float]` | Mean TTFS by duration bucket |

**Sources:** [src/stt_benchmark/analysis/statistics.py:56-73]()

---

## Practical Application

### Using Statistics for Service Selection

When comparing services, consider multiple metrics together:

1. **Production SLA Planning**: Use P95 TTFS as your latency target
2. **Accuracy Requirements**: Compare Pooled WER across services
3. **Consistency**: Check StdDev and Perfect % for reliability
4. **Scale Behavior**: Review duration breakdown for long utterances

Example decision matrix from README results:

| Service | Best For | Trade-off |
|---------|----------|-----------|
| Soniox | High accuracy, low latency | Highest pooled WER performance |
| Deepgram | Balanced performance | Good accuracy with excellent P95 |
| AWS | Accuracy priority | Higher latency for better WER |

**Sources:** [README.md:9-20](), [README.md:32-35]()

### Statistical Queries

Common SQL queries for statistical analysis:

```sql
-- Raw percentile calculation verification
SELECT service_name, ttfb_seconds
FROM benchmark_results
WHERE error IS NULL AND service_name = 'deepgram'
ORDER BY ttfb_seconds;

-- WER distribution analysis
SELECT service_name,
       COUNT(*) as samples,
       AVG(wer) as mean_wer,
       SUM(CASE WHEN wer = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as perfect_pct
FROM wer_metrics
GROUP BY service_name;

-- Duration bucket verification
SELECT 
  CASE 
    WHEN audio_duration_seconds < 2 THEN '0-2s'
    WHEN audio_duration_seconds < 5 THEN '2-5s'
    WHEN audio_duration_seconds < 10 THEN '5-10s'
    ELSE '10s+'
  END as bucket,
  AVG(ttfb_seconds) as mean_ttfs,
  COUNT(*) as count
FROM benchmark_results
WHERE service_name = 'deepgram' AND error IS NULL
GROUP BY bucket;
```

**Sources:** [docs/analysis.md:306-342]()

---

# Page: Pareto Frontier Plots

# Pareto Frontier Plots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/README.md](scripts/README.md)
- [scripts/pareto-frontier-plot.py](scripts/pareto-frontier-plot.py)
- [scripts/plot-config.json](scripts/plot-config.json)

</details>



This page explains how to generate and interpret Pareto frontier plots that visualize the trade-off between TTFS latency and Semantic WER accuracy across STT services. These plots help identify services that offer optimal combinations of speed and accuracy.

For detailed configuration options including config files and CLI arguments, see [Plot Configuration](#7.3.1). For understanding the underlying statistical metrics, see [Statistical Analysis](#7.2). For interpreting the raw report data, see [Understanding Reports](#7.1).

---

## Overview

Pareto frontier plots provide a visual representation of the latency-accuracy trade-off by plotting each STT service as a point on a scatter plot with TTFS latency (milliseconds) on the x-axis and Semantic WER (percentage) on the y-axis. The plot highlights **Pareto-optimal services**—those where no other service is better on both metrics simultaneously.

The script is located at [scripts/pareto-frontier-plot.py:1-414]() and can be executed directly or imported as a module.

**Sources:** [scripts/pareto-frontier-plot.py:1-10](), [scripts/README.md:1-6]()

---

## Generating Plots

### Basic Usage

The simplest way to generate a plot with default settings:

```bash
python scripts/pareto-frontier-plot.py
```

This generates plots for all services with complete metrics, using median and P95 latency, and saves them to the `assets/` directory.

### Common Usage Patterns

```bash
# Plot specific services only
python scripts/pareto-frontier-plot.py -s deepgram assemblyai soniox

# Generate only P95 latency plot
python scripts/pareto-frontier-plot.py -l p95

# Save to custom location
python scripts/pareto-frontier-plot.py -o results/my_plot.png

# Use configuration file
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json

# Display plot interactively
python scripts/pareto-frontier-plot.py --show
```

**Sources:** [scripts/README.md:9-21](), [scripts/pareto-frontier-plot.py:297-334]()

---

## Data Flow Architecture

```mermaid
graph TB
    subgraph "Database Layer"
        ResultsDB["results.db<br/>(SQLite)"]
        ServicesTable["services with<br/>benchmark results"]
        TranscriptStats["transcript statistics<br/>(TTFS metrics)"]
        WERSummary["WER summary<br/>(pooled WER)"]
    end
    
    subgraph "Data Retrieval"
        GetDataFunc["get_data_from_db()"]
        DBInit["Database.initialize()"]
        GetServices["get_services_with_results()"]
        GetTranscriptStats["get_service_transcript_stats()"]
        GetServiceSummary["get_service_summary()"]
    end
    
    subgraph "Data Processing"
        DataDict["data dict:<br/>{service: {ttfb_median,<br/>ttfb_p95, ttfb_p99,<br/>pooled_wer}}"]
        FilterServices["filter_services()<br/>(optional)"]
        ApplyDisplayNames["apply_display_names()<br/>(optional)"]
    end
    
    subgraph "Plot Generation"
        PlotFunc["plot_pareto_frontier()"]
        CalcPareto["Calculate<br/>Pareto optimal<br/>services"]
        DrawScatter["Draw scatter plot<br/>with labels"]
        DrawFrontier["Draw frontier line"]
        AddAnnotations["Add bottom panel<br/>with optimal services"]
    end
    
    subgraph "Output"
        PNGFile["PNG file(s)<br/>(one per latency metric)"]
    end
    
    ResultsDB --> DBInit
    DBInit --> GetServices
    GetServices --> GetTranscriptStats
    GetServices --> GetServiceSummary
    GetTranscriptStats --> DataDict
    GetServiceSummary --> DataDict
    
    GetDataFunc --> DataDict
    DataDict --> FilterServices
    FilterServices --> ApplyDisplayNames
    ApplyDisplayNames --> PlotFunc
    
    PlotFunc --> CalcPareto
    CalcPareto --> DrawScatter
    DrawScatter --> DrawFrontier
    DrawFrontier --> AddAnnotations
    AddAnnotations --> PNGFile
```

**Sources:** [scripts/pareto-frontier-plot.py:20-46](), [scripts/pareto-frontier-plot.py:49-233]()

---

## Latency Metrics

The script supports three latency metrics, each generating a separate plot:

| Metric | Database Key | Label | Filename Suffix | Description |
|--------|--------------|-------|-----------------|-------------|
| `median` | `ttfb_median` | TTFS Median | _(none)_ | Typical latency (50th percentile) |
| `p95` | `ttfb_p95` | TTFS P95 | `_p95` | 95th percentile latency |
| `p99` | `ttfb_p99` | TTFS P99 | `_p99` | Worst-case latency (99th percentile) |

The `LATENCY_METRICS` dictionary at [scripts/pareto-frontier-plot.py:13-17]() defines these mappings. When multiple metrics are specified, the script generates one plot file per metric with appropriate suffixes.

**Sources:** [scripts/pareto-frontier-plot.py:13-17](), [scripts/README.md:25-31]()

---

## Plot Components

The plot generated by `plot_pareto_frontier()` includes several key visual elements:

```mermaid
graph TB
    subgraph "Plot Canvas (10 x 8.5 inches)"
        MainChart["Main Chart Area<br/>(scatter plot)"]
        BottomPanel["Bottom Panel<br/>(Pareto services)"]
    end
    
    subgraph "Main Chart Elements"
        ScatterPoints["Scatter points<br/>(one per service)"]
        ServiceLabels["Service labels<br/>(auto-positioned)"]
        FrontierLine["Pareto frontier line<br/>(red dashed)"]
        ReferenceLines["Reference lines<br/>(best TTFS & WER)"]
        IdealAnnotation["'← ideal' annotation<br/>(bottom-left)"]
        GridLines["Grid lines"]
    end
    
    subgraph "Bottom Panel Elements"
        BackgroundBox["Green rounded box"]
        PanelTitle["'Pareto Frontier Services'"]
        Description["Explanation text"]
        ServiceList["List of optimal services<br/>with TTFS and WER"]
    end
    
    MainChart --> ScatterPoints
    MainChart --> ServiceLabels
    MainChart --> FrontierLine
    MainChart --> ReferenceLines
    MainChart --> IdealAnnotation
    MainChart --> GridLines
    
    BottomPanel --> BackgroundBox
    BottomPanel --> PanelTitle
    BottomPanel --> Description
    BottomPanel --> ServiceList
```

### Scatter Points and Labels

Each service with complete TTFS and WER metrics is plotted as a point at coordinates `(ttfb_value, pooled_wer)`. Labels are automatically positioned using the `adjustText` library to avoid overlaps, with gray arrows connecting labels to points when necessary [scripts/pareto-frontier-plot.py:115-123]().

### Pareto Frontier Line

A red dashed line connects all Pareto-optimal services, sorted by TTFS from fastest to slowest [scripts/pareto-frontier-plot.py:156-172](). The line uses markers with white edges for visibility.

### Reference Lines

Two perpendicular dashed lines mark the best TTFS (vertical blue line) and best WER (horizontal green line) across all services [scripts/pareto-frontier-plot.py:126-129](). The intersection represents the theoretical ideal (which no single service achieves).

### Bottom Panel

A green-tinted panel lists all Pareto-optimal services with their specific TTFS and WER values [scripts/pareto-frontier-plot.py:175-224](). This panel is positioned below the main chart using figure coordinates.

**Sources:** [scripts/pareto-frontier-plot.py:49-233]()

---

## Pareto Optimality Calculation

The script determines Pareto-optimal services using a dominance check algorithm:

```mermaid
graph TB
    Start["Start with all services"]
    
    subgraph "For Each Service"
        CheckDominated["Check if dominated by<br/>any other service"]
        
        subgraph "Dominance Test"
            CompareOther["For each other service"]
            BothBetter["Other service has<br/>TTFS ≤ this AND<br/>WER ≤ this"]
            AtLeastOneBetter["Other service has<br/>TTFS < this OR<br/>WER < this"]
            IsDominated["Mark as dominated"]
        end
        
        IsNotDominated["Add to Pareto set"]
    end
    
    SortByTTFS["Sort Pareto set<br/>by TTFS (ascending)"]
    DrawFrontier["Connect points<br/>with frontier line"]
    
    Start --> CheckDominated
    CheckDominated --> CompareOther
    CompareOther --> BothBetter
    BothBetter --> AtLeastOneBetter
    AtLeastOneBetter --> IsDominated
    BothBetter -->|"No (not dominated)"| IsNotDominated
    IsNotDominated --> SortByTTFS
    SortByTTFS --> DrawFrontier
```

The algorithm implementation at [scripts/pareto-frontier-plot.py:140-153]() checks each service against all others. A service is **dominated** if another service has both:
1. TTFS ≤ this service's TTFS, AND
2. WER ≤ this service's WER, AND
3. At least one metric is strictly better (< rather than ≤)

Services that are not dominated by any other service form the Pareto frontier.

**Sources:** [scripts/pareto-frontier-plot.py:140-153]()

---

## Service Filtering and Display Names

The script supports two data transformation operations:

### Service Filtering

The `filter_services()` function at [scripts/pareto-frontier-plot.py:271-294]() restricts the plot to specified services. Matching is case-insensitive, and the function warns if requested services are not found in the data:

```python
# Example: only plot these three services
data = filter_services(data, ["deepgram", "assemblyai", "soniox"])
```

### Display Name Mapping

The `apply_display_names()` function at [scripts/pareto-frontier-plot.py:261-268]() remaps internal service keys to human-readable labels:

```python
# Example: map internal keys to display labels
display_names = {"deepgram": "Deepgram", "assemblyai": "AssemblyAI"}
data = apply_display_names(data, display_names)
```

Both functions preserve the original data structure (metrics remain unchanged) and only affect which services appear and how they are labeled.

**Sources:** [scripts/pareto-frontier-plot.py:261-294]()

---

## Plot Generation Flow

```mermaid
graph TB
    CLIEntry["main()<br/>Parse arguments"]
    LoadConfig["load_config_file()<br/>(optional)"]
    ResolveSettings["Resolve settings:<br/>CLI > config > defaults"]
    
    FetchData["get_data_from_db()<br/>Fetch all service metrics"]
    
    CheckData{"Data<br/>available?"}
    NoDataExit["Exit: 'No data found'"]
    
    FilterOp["filter_services()<br/>(if --services specified)"]
    DisplayOp["apply_display_names()<br/>(if display_names in config)"]
    
    DetermineMetrics["Determine metrics to plot<br/>(default: median, p95)"]
    
    LoopMetrics["For each latency metric"]
    
    GeneratePlot["plot_pareto_frontier()<br/>Create visualization"]
    SavePNG["Save PNG file<br/>(with metric suffix)"]
    ShowInteractive["plt.show()<br/>(if --show flag)"]
    
    CLIEntry --> LoadConfig
    LoadConfig --> ResolveSettings
    ResolveSettings --> FetchData
    FetchData --> CheckData
    CheckData -->|"No"| NoDataExit
    CheckData -->|"Yes"| FilterOp
    FilterOp --> DisplayOp
    DisplayOp --> DetermineMetrics
    DetermineMetrics --> LoopMetrics
    LoopMetrics --> GeneratePlot
    GeneratePlot --> SavePNG
    SavePNG --> ShowInteractive
    ShowInteractive --> LoopMetrics
```

The main execution flow at [scripts/pareto-frontier-plot.py:297-413]() follows this sequence:

1. Parse CLI arguments and load config file (if specified)
2. Resolve settings with precedence: CLI args > config file > defaults
3. Fetch data from database via `get_data_from_db()`
4. Apply service filtering and display name mapping
5. For each latency metric, generate a separate plot file
6. Save to PNG with appropriate filename suffix

**Sources:** [scripts/pareto-frontier-plot.py:297-413]()

---

## Interpreting the Plot

### Reading the Axes

- **X-axis (TTFS):** Lower values = faster response times. Production voice agents prefer services on the left side of the plot.
- **Y-axis (Semantic WER):** Lower values = higher accuracy. Production systems prefer services on the bottom of the plot.
- **Ideal location:** Bottom-left corner (low latency AND low WER)

### Understanding the Frontier

Services on the Pareto frontier represent different trade-off points:
- **Leftmost point:** Fastest service on the frontier (but possibly higher WER)
- **Bottommost point:** Most accurate service on the frontier (but possibly slower)
- **Middle points:** Balanced trade-offs between speed and accuracy

Services **not** on the frontier are strictly dominated—there exists at least one service that is both faster and more accurate.

### Use Cases

Different applications have different priorities:
- **Low-latency requirements:** Choose services on the left side of the frontier
- **High-accuracy requirements:** Choose services on the bottom of the frontier
- **Balanced requirements:** Choose middle points on the frontier

The reference lines show the best individual metrics: the vertical line shows the fastest service overall, the horizontal line shows the most accurate service overall. The Pareto frontier shows which combinations are actually available.

**Sources:** [scripts/pareto-frontier-plot.py:100-138](), [scripts/README.md:1-6]()

---

## Example Plot Structure

For a dataset with 10 services where 4 are Pareto-optimal, the plot structure would be:

```mermaid
graph LR
    subgraph "All Services (scatter points)"
        Service1["Service A<br/>100ms, 2.5%"]
        Service2["Service B<br/>150ms, 2.0%"]
        Service3["Service C<br/>200ms, 4.0%"]
        Service4["Service D<br/>120ms, 3.0%"]
        Service5["Service E<br/>180ms, 2.8%"]
        Service6["Service F<br/>250ms, 3.5%"]
    end
    
    subgraph "Pareto Frontier (connected line)"
        Optimal1["Service A<br/>100ms, 2.5%<br/>⭐ Fastest"]
        Optimal2["Service D<br/>120ms, 3.0%"]
        Optimal3["Service B<br/>150ms, 2.0%<br/>⭐ Most accurate"]
    end
    
    Optimal1 -.->|"Frontier line"| Optimal2
    Optimal2 -.->|"Frontier line"| Optimal3
    
    Service1 --> Optimal1
    Service2 --> Optimal3
    Service4 --> Optimal2
```

In this example:
- **Service A** is Pareto-optimal (fastest, though not most accurate)
- **Service B** is Pareto-optimal (most accurate, though not fastest)
- **Service D** is Pareto-optimal (balanced trade-off)
- **Service C, E, F** are dominated (not on frontier)

The bottom panel would list: "Service A: 100ms, WER 2.50%    Service D: 120ms, WER 3.00%    Service B: 150ms, WER 2.00%"

**Sources:** [scripts/pareto-frontier-plot.py:140-224]()

---

## Output Files

When generating multiple plots, the script uses filename suffixes to distinguish them:

```
# Default output directory structure
assets/
├── stt_pareto_frontier.png      # Median latency plot
├── stt_pareto_frontier_p95.png  # P95 latency plot
└── stt_pareto_frontier_p99.png  # P99 latency plot
```

The suffix logic at [scripts/pareto-frontier-plot.py:393-409]() handles both directory and file path outputs:
- **Directory output:** Generates `{basename}{suffix}.png` for each metric
- **File path output:** Appends suffix before extension: `{stem}{suffix}{ext}`

**Sources:** [scripts/pareto-frontier-plot.py:393-409](), [scripts/README.md:27-31]()

---

## Dependencies

The script requires two external visualization libraries:

```bash
# Install plotting dependencies
uv add matplotlib adjustText
```

- **matplotlib:** Core plotting library [scripts/pareto-frontier-plot.py:57]()
- **adjustText:** Automatic label positioning to avoid overlaps [scripts/pareto-frontier-plot.py:58]()

The script checks for these imports and provides helpful error messages if they are missing [scripts/pareto-frontier-plot.py:56-65]().

**Sources:** [scripts/pareto-frontier-plot.py:56-65]()

---

# Page: Plot Configuration

# Plot Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/README.md](scripts/README.md)
- [scripts/pareto-frontier-plot.py](scripts/pareto-frontier-plot.py)
- [scripts/plot-config.json](scripts/plot-config.json)

</details>



This page documents how to configure the Pareto frontier plot generation using `plot-config.json` and command-line arguments. It covers all available configuration options, precedence rules, and common customization scenarios.

For understanding the plots themselves, see [Pareto Frontier Plots](#7.3). For interpreting the metrics displayed, see [Statistical Analysis](#7.2).

---

## Overview

The `pareto-frontier-plot.py` script supports two configuration methods:

1. **Command-line arguments** — Direct flags for one-off customization
2. **JSON configuration file** — Reusable configuration for consistent plot generation

CLI arguments always take precedence over config file values, which in turn override built-in defaults. This allows maintaining a baseline configuration in a file while making targeted adjustments via CLI flags.

**Sources:** [scripts/pareto-frontier-plot.py:297-334](), [scripts/README.md:1-62]()

---

## Configuration Resolution Flow

```mermaid
flowchart TD
    CLI["CLI Arguments<br/>(argparse)"]
    File["Config File<br/>(JSON)"]
    Defaults["Built-in Defaults"]
    
    Parse["parse_args()"]
    LoadConfig["load_config_file()"]
    
    Resolve["Configuration Resolution"]
    
    OutputFinal["output: Path"]
    LatencyFinal["latency: list[str]"]
    ServicesFinal["services: list[str] | None"]
    DisplayFinal["display_names: dict[str, str]"]
    ShowFinal["show: bool"]
    
    CLI --> Parse
    File --> LoadConfig
    
    Parse --> Resolve
    LoadConfig --> Resolve
    Defaults --> Resolve
    
    Resolve -->|"args.output or file_config.get('output', 'assets/')"| OutputFinal
    Resolve -->|"args.latency or file_config.get('latency', ['median', 'p95'])"| LatencyFinal
    Resolve -->|"args.services or file_config.get('services', None)"| ServicesFinal
    Resolve -->|"file_config.get('display_names', {})"| DisplayFinal
    Resolve -->|"args.show if not None else file_config.get('show', False)"| ShowFinal
    
    OutputFinal --> Execute["plot_pareto_frontier()"]
    LatencyFinal --> Execute
    ServicesFinal --> Execute
    DisplayFinal --> Execute
    ShowFinal --> Execute
```

**Configuration Priority (highest to lowest):**
1. CLI arguments (if provided)
2. Config file values (if file specified and key present)
3. Default values

**Sources:** [scripts/pareto-frontier-plot.py:336-348]()

---

## Configuration File Format

The config file uses JSON format and supports five optional keys. All keys can be omitted to use defaults.

### JSON Schema

```mermaid
graph TB
    ConfigFile["plot-config.json"]
    
    Services["services<br/>list of strings"]
    DisplayNames["display_names<br/>object (dict)"]
    Latency["latency<br/>string or array"]
    Output["output<br/>string (path)"]
    Show["show<br/>boolean"]
    
    ConfigFile --> Services
    ConfigFile --> DisplayNames
    ConfigFile --> Latency
    ConfigFile --> Output
    ConfigFile --> Show
    
    Services -->|"filter_services()"| FilteredData["Filtered service data"]
    DisplayNames -->|"apply_display_names()"| RemappedData["Remapped service keys"]
    Latency -->|Controls| MetricLoop["Metric iteration loop"]
    Output -->|Determines| PathLogic["Output path logic"]
    Show -->|"plt.show()"| Interactive["Interactive display"]
    
    FilteredData --> PlotGeneration["plot_pareto_frontier()"]
    RemappedData --> PlotGeneration
    MetricLoop --> PlotGeneration
    PathLogic --> PlotGeneration
    Interactive --> PlotGeneration
```

**Sources:** [scripts/pareto-frontier-plot.py:236-258](), [scripts/plot-config.json:1-29]()

### Configuration Keys

| Key | Type | Description | Default |
|-----|------|-------------|---------|
| `services` | `list[str]` | Service names to include in plot | All available services |
| `display_names` | `dict[str, str]` | Maps service keys to display labels | No remapping (use service keys) |
| `latency` | `str` or `list[str]` | Latency metrics to plot: `"median"`, `"p95"`, `"p99"`, or array | `["median", "p95"]` |
| `output` | `str` | Output file path or directory | `"assets/"` |
| `show` | `bool` | Display plot interactively after generation | `false` |

**Sources:** [scripts/README.md:53-61]()

### Example Configuration

```json
{
  "services": ["deepgram", "assemblyai", "soniox"],
  "display_names": {
    "deepgram": "Deepgram",
    "assemblyai": "AssemblyAI",
    "soniox": "Soniox"
  },
  "latency": ["median", "p95"],
  "output": "assets/",
  "show": false
}
```

**Sources:** [scripts/README.md:39-51](), [scripts/plot-config.json:1-29]()

---

## CLI Arguments

### Argument Reference Table

| Flag | Description | Type | Default |
|------|-------------|------|---------|
| `-o`, `--output` | Output file path or directory | `str` | `"assets/"` |
| `-l`, `--latency` | Latency metrics to plot (space-separated) | `list[str]` | `["median", "p95"]` |
| `-s`, `--services` | Services to include (space-separated) | `list[str]` | All available |
| `-c`, `--config` | Path to JSON config file | `str` | None |
| `--show` | Display plot interactively | `flag` | `false` |

**Sources:** [scripts/pareto-frontier-plot.py:297-334](), [scripts/README.md:23-32]()

### Usage Examples

```bash
# Plot all services using defaults
python scripts/pareto-frontier-plot.py

# Plot specific services
python scripts/pareto-frontier-plot.py -s deepgram assemblyai soniox

# Use config file
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json

# Config file with CLI override
python scripts/pareto-frontier-plot.py -c scripts/plot-config.json --latency p95

# Plot only P99 latency to custom path
python scripts/pareto-frontier-plot.py -l p99 -o results/p99_plot.png

# Interactive mode with specific services
python scripts/pareto-frontier-plot.py -s deepgram openai_realtime --show
```

**Sources:** [scripts/README.md:9-21]()

---

## Configuration Options Detail

### Services Filtering

The `services` option controls which STT services appear in the plot.

**Behavior:**
- Matching is case-insensitive
- Services must exist in database with both benchmark and WER results
- Missing services trigger a warning listing available services

**Code Flow:**

```mermaid
flowchart LR
    Input["services config<br/>['deepgram', 'assemblyai']"]
    
    GetData["get_data_from_db()"]
    AllData["data: dict<br/>{service: metrics}"]
    
    Filter["filter_services(data, services)"]
    
    Lowercase["Build case-insensitive lookup<br/>available = {k.lower(): k}"]
    Match["Match each requested service"]
    
    Found["Add to filtered dict"]
    Missing["Add to missing list"]
    
    Warn["Print warning if missing"]
    Return["Return filtered data"]
    
    Input --> Filter
    GetData --> AllData
    AllData --> Filter
    
    Filter --> Lowercase
    Lowercase --> Match
    Match -->|Found| Found
    Match -->|Not found| Missing
    
    Missing --> Warn
    Found --> Return
    Warn --> Return
```

**Implementation:** [scripts/pareto-frontier-plot.py:271-294]()

**Sources:** [scripts/pareto-frontier-plot.py:271-294](), [scripts/pareto-frontier-plot.py:356-361]()

### Display Names Remapping

The `display_names` option remaps service keys to human-friendly labels for plot rendering.

**Behavior:**
- Matching is case-insensitive on service keys
- Only affects plot labels, not database queries
- Services without a mapping retain their original key

**Example:**
```json
{
  "display_names": {
    "openai_realtime": "OpenAI",
    "deepgram": "Deepgram",
    "assemblyai": "AssemblyAI"
  }
}
```

The service stored as `"openai_realtime"` in the database will appear as `"OpenAI"` on the plot.

**Implementation:** [scripts/pareto-frontier-plot.py:261-268]()

**Sources:** [scripts/pareto-frontier-plot.py:261-268](), [scripts/pareto-frontier-plot.py:363-365]()

### Latency Metrics

The `latency` option determines which TTFS percentiles to plot. Each metric generates a separate plot file.

**Available Metrics:**

```mermaid
graph LR
    LatencyConfig["latency config"]
    
    Median["median<br/>ttfb_median<br/>TTFS Median"]
    P95["p95<br/>ttfb_p95<br/>TTFS P95"]
    P99["p99<br/>ttfb_p99<br/>TTFS P99"]
    
    MedianPlot["stt_pareto_frontier.png"]
    P95Plot["stt_pareto_frontier_p95.png"]
    P99Plot["stt_pareto_frontier_p99.png"]
    
    LatencyConfig -->|"'median'"| Median
    LatencyConfig -->|"'p95'"| P95
    LatencyConfig -->|"'p99'"| P99
    
    Median -->|"suffix: ''"| MedianPlot
    P95 -->|"suffix: '_p95'"| P95Plot
    P99 -->|"suffix: '_p99'"| P99Plot
```

**Metric Definitions:** [scripts/pareto-frontier-plot.py:13-17]()

| Metric | Database Key | Plot Label | Filename Suffix |
|--------|--------------|------------|-----------------|
| `median` | `ttfb_median` | "TTFS Median" | `` (empty) |
| `p95` | `ttfb_p95` | "TTFS P95" | `_p95` |
| `p99` | `ttfb_p99` | "TTFS P99" | `_p99` |

**Sources:** [scripts/pareto-frontier-plot.py:13-17](), [scripts/pareto-frontier-plot.py:376-409]()

### Output Path Handling

The `output` option supports both file paths and directories with intelligent naming logic.

**Output Logic Flow:**

```mermaid
flowchart TD
    Output["output config"]
    
    CheckType{"Is directory or<br/>ends with '/'?"}
    
    Directory["Directory mode"]
    FilePath["File path mode"]
    
    CreateDir["output_path.mkdir()"]
    UseDir["Use as-is"]
    
    SingleMetric{"len(metrics) == 1?"}
    MultipleMetrics{"len(metrics) > 1?"}
    
    DirectFile["Use output path directly"]
    AppendSuffix["Append metric suffix<br/>to stem"]
    
    BuildName["default_basename + suffix + .png"]
    
    Output --> CheckType
    CheckType -->|Yes| Directory
    CheckType -->|No| FilePath
    
    Directory --> CreateDir
    CreateDir --> BuildName
    
    FilePath --> SingleMetric
    SingleMetric -->|Yes| DirectFile
    SingleMetric -->|No| MultipleMetrics
    
    MultipleMetrics --> AppendSuffix
```

**Examples:**

| Config | Metrics | Result |
|--------|---------|--------|
| `"assets/"` | `["median"]` | `assets/stt_pareto_frontier.png` |
| `"assets/"` | `["median", "p95"]` | `assets/stt_pareto_frontier.png`<br/>`assets/stt_pareto_frontier_p95.png` |
| `"results/plot.png"` | `["p95"]` | `results/plot.png` |
| `"results/plot.png"` | `["median", "p99"]` | `results/plot.png`<br/>`results/plot_p99.png` |

**Implementation:** [scripts/pareto-frontier-plot.py:390-409]()

**Sources:** [scripts/pareto-frontier-plot.py:390-409]()

### Interactive Display

The `show` option controls whether plots are displayed interactively using `matplotlib`'s display backend.

**Behavior:**
- When `true`, calls `plt.show()` after saving each plot
- Blocks execution until plot window is closed
- Useful for immediate visual feedback during development
- Does not affect plot file generation

**Implementation:** [scripts/pareto-frontier-plot.py:230-231]()

**Sources:** [scripts/pareto-frontier-plot.py:230-231]()

---

## Common Configuration Scenarios

### Production Report Generation

Consistent plot generation for documentation with specific branding:

```json
{
  "services": [
    "assemblyai",
    "deepgram",
    "google",
    "openai_realtime",
    "soniox"
  ],
  "display_names": {
    "openai_realtime": "OpenAI",
    "assemblyai": "AssemblyAI",
    "deepgram": "Deepgram",
    "google": "Google",
    "soniox": "Soniox"
  },
  "latency": ["p95"],
  "output": "docs/assets/",
  "show": false
}
```

**Sources:** [scripts/plot-config.json:1-29]()

### Quick Service Comparison

Ad-hoc comparison of two services with immediate visual feedback:

```bash
python scripts/pareto-frontier-plot.py \
  -s deepgram openai_realtime \
  -l median p95 p99 \
  --show
```

### Testing New Services

Generate plots with test database results:

```bash
# First, ensure test database has data (see section 6.3)
# Then generate plots from test results
export DB_PATH="stt_benchmark_data/test_results.db"
python scripts/pareto-frontier-plot.py -o test_plots/ --show
```

---

## Data Source Integration

The plot script reads metrics directly from the database using the `Database` class:

```mermaid
flowchart TB
    Script["pareto-frontier-plot.py"]
    
    GetData["get_data_from_db()"]
    DB["Database()<br/>storage/database.py"]
    
    Initialize["db.initialize()"]
    GetServices["db.get_services_with_results()"]
    GetTranscript["db.get_service_transcript_stats()"]
    GetWER["db.get_service_summary()"]
    
    ResultsDB[("results.db<br/>or test_results.db")]
    
    BenchmarkTable["benchmark_results table<br/>(TTFS data)"]
    WERTable["wer_metrics table<br/>(WER data)"]
    
    Combine["Combine metrics<br/>into data dict"]
    
    Script --> GetData
    GetData --> DB
    DB --> Initialize
    Initialize --> ResultsDB
    
    GetData --> GetServices
    GetServices --> ResultsDB
    
    GetData --> GetTranscript
    GetTranscript --> BenchmarkTable
    
    GetData --> GetWER
    GetWER --> WERTable
    
    GetTranscript --> Combine
    GetWER --> Combine
    
    Combine -->|"Convert to ms/percentage"| DataDict["data: dict[str, dict]<br/>{service: {ttfb_*, pooled_wer}}"]
```

**Key Database Queries:**
- `get_services_with_results()` — Returns list of (service_name, model_name) tuples
- `get_service_transcript_stats()` — Returns TTFS percentiles (median, P95, P99) in seconds
- `get_service_summary()` — Returns pooled WER as decimal (0.0-1.0)

**Unit Conversions:** [scripts/pareto-frontier-plot.py:36-41]()
- TTFS: seconds → milliseconds (`* 1000`)
- WER: decimal → percentage (`* 100`)

**Sources:** [scripts/pareto-frontier-plot.py:20-46]()

---

## Error Handling

### Missing Services

When requested services don't exist in the database:

```
Warning: services not found in data: groq, whisper
Available services: assemblyai, aws, azure, deepgram, google, openai_realtime
```

The script continues with available services rather than failing.

**Sources:** [scripts/pareto-frontier-plot.py:290-292]()

### Invalid Latency Metrics

```bash
python scripts/pareto-frontier-plot.py -l average p50
# Output:
# Invalid latency metrics: average, p50
# Valid options: median, p95, p99
```

**Sources:** [scripts/pareto-frontier-plot.py:383-387]()

### Missing Config File

```bash
python scripts/pareto-frontier-plot.py -c nonexistent.json
# Output:
# Config file not found: nonexistent.json
```

**Sources:** [scripts/pareto-frontier-plot.py:247-249]()

### Invalid JSON

```bash
python scripts/pareto-frontier-plot.py -c malformed.json
# Output:
# Invalid JSON in config file: Expecting ',' delimiter: line 5 column 3 (char 89)
```

**Sources:** [scripts/pareto-frontier-plot.py:254-256]()

### No Data Available

When database has no services with both benchmark and WER results:

```
No data found. Run benchmarks and WER calculation first.
```

**Sources:** [scripts/pareto-frontier-plot.py:352-354]()

---

## Dependencies

The plotting script requires additional Python packages not included in the core benchmark dependencies:

| Package | Purpose | Install Command |
|---------|---------|-----------------|
| `matplotlib` | Plot rendering | `uv add matplotlib` |
| `adjustText` | Label positioning to avoid overlaps | `uv add adjustText` |

These are optional dependencies—only needed if generating plots.

**Import Error Handling:** [scripts/pareto-frontier-plot.py:56-65]()

**Sources:** [scripts/pareto-frontier-plot.py:56-65]()

---

# Page: Data & Database

# Data & Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



This page documents the data model, database schema, data sources, and file storage organization used by the STT Benchmark system. All benchmark data is persisted in SQLite databases and the filesystem.

For information about generating and managing ground truth transcriptions, see [Ground Truth Management](#3.3). For details on WER calculation and storage, see [Semantic WER Evaluation](#5).

---

## Database Architecture

The system uses SQLite for persistent storage, with a dual-database architecture that separates production benchmarks from test runs.

### Database Files

```mermaid
graph TB
    subgraph "Production Environment"
        MainDB["results.db<br/>SQLite Database"]
        MainPath["stt_benchmark_data/results.db"]
    end
    
    subgraph "Test Environment"
        TestDB["test_results.db<br/>SQLite Database"]
        TestPath["stt_benchmark_data/test_results.db"]
    end
    
    subgraph "Database Access Layer"
        GetDB["get_db()"]
        TestFlag["--test flag on CLI commands"]
    end
    
    CLI["CLI Commands"] --> TestFlag
    TestFlag -->|"test=False (default)"| GetDB
    TestFlag -->|"test=True"| GetDB
    GetDB -->|"Returns connection to"| MainDB
    GetDB -->|"Returns connection to"| TestDB
    
    MainDB -.->|"Located at"| MainPath
    TestDB -.->|"Located at"| TestPath
    
    Note1["Production benchmarks<br/>Main analysis results"]
    Note2["Safe experimentation<br/>Service config testing"]
    
    MainDB --- Note1
    TestDB --- Note2
```

**Sources:** [README.md:203-221](), [docs/cli.md:519-527]()

| Database | File Path | Purpose | CLI Flag |
|----------|-----------|---------|----------|
| **Production** | `stt_benchmark_data/results.db` | Main benchmark data for analysis and reporting | Default (no flag) |
| **Test** | `stt_benchmark_data/test_results.db` | Isolated testing without affecting production | `--test` |

**Key points:**
- Both databases have identical schemas (5 tables each)
- Samples are auto-copied from production to test on first use
- Ground truth must be imported separately to each database
- Audio files on the filesystem are shared by both databases

**Sources:** [README.md:203-221](), [docs/cli.md:519-527](), Diagram 3 from high-level architecture

---

## Database Schema

### Schema Overview

The database contains 5 tables that form a relational model for benchmark data:

```mermaid
erDiagram
    samples ||--o{ benchmark_results : "has many"
    samples ||--o| ground_truths : "has one"
    samples {
        text sample_id PK
        int dataset_index
        text dataset_name
        float audio_duration_seconds
        text audio_file_path
        timestamp created_at
    }
    
    benchmark_results ||--o| wer_metrics : "has one"
    benchmark_results {
        int id PK
        text sample_id FK
        text service_name
        text model
        float ttfb_seconds
        text transcription
        text error
        timestamp created_at
    }
    
    ground_truths {
        text sample_id PK_FK
        text transcription
        text original_transcription
        text model
        text verified_by
        timestamp verified_at
        timestamp created_at
    }
    
    wer_metrics ||--o| semantic_wer_traces : "has one"
    wer_metrics {
        int id PK
        text sample_id FK
        text service_name
        text model
        float wer
        int substitutions
        int deletions
        int insertions
        int reference_words
        text normalized_reference
        text normalized_hypothesis
        timestamp created_at
    }
    
    semantic_wer_traces {
        int id PK
        text sample_id FK
        text service_name
        text model
        text trace
        text claude_model
        timestamp created_at
    }
```

**Sources:** [README.md:212-221](), [docs/cli.md:472-489](), [docs/analysis.md:307-343]()

### Data Flow

```mermaid
graph LR
    subgraph "Data Sources"
        HF["HuggingFace Dataset<br/>pipecat-ai/smart-turn-data-v3.1"]
        Audio["16kHz PCM Audio Files"]
    end
    
    subgraph "samples table"
        SampleRec["sample_id<br/>dataset_index<br/>audio_file_path<br/>audio_duration_seconds"]
    end
    
    subgraph "benchmark_results table"
        BenchRec["sample_id<br/>service_name<br/>ttfb_seconds<br/>transcription"]
    end
    
    subgraph "ground_truths table"
        GTRec["sample_id<br/>transcription<br/>original_transcription<br/>verified_by"]
    end
    
    subgraph "wer_metrics table"
        WERRec["sample_id<br/>service_name<br/>wer<br/>substitutions/deletions/insertions<br/>normalized_reference/hypothesis"]
    end
    
    subgraph "semantic_wer_traces table"
        TraceRec["sample_id<br/>service_name<br/>trace<br/>claude_model"]
    end
    
    HF -->|"download command"| Audio
    Audio -->|"Registers metadata"| SampleRec
    
    SampleRec -->|"run command"| BenchRec
    SampleRec -->|"ground-truth command"| GTRec
    
    BenchRec -->|"Requires"| WERRec
    GTRec -->|"Requires"| WERRec
    
    WERRec -->|"Stores reasoning"| TraceRec
```

**Sources:** [README.md:96-221](), Diagram 1 from high-level architecture

---

## Table Schemas

### samples

Stores metadata about downloaded audio samples. Each sample has a unique identifier and references an audio file on disk.

| Column | Type | Description |
|--------|------|-------------|
| `sample_id` | TEXT (PK) | Unique identifier (UUID or hash) |
| `dataset_index` | INTEGER | Position in source dataset (for reproducibility) |
| `dataset_name` | TEXT | Source dataset identifier |
| `audio_duration_seconds` | REAL | Duration of audio file |
| `audio_file_path` | TEXT | Relative path to PCM file in `stt_benchmark_data/audio/` |
| `created_at` | TIMESTAMP | When sample was downloaded |

**Purpose:** Track available samples for benchmarking. Provides the foundation for joining benchmark results with audio metadata.

**Populated by:** `download` command when fetching samples from HuggingFace datasets.

**Sources:** [README.md:212-221](), [docs/cli.md:24-53]()

---

### benchmark_results

Stores transcription results and TTFS latency measurements from STT service runs.

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER (PK) | Auto-increment primary key |
| `sample_id` | TEXT (FK) | References `samples.sample_id` |
| `service_name` | TEXT | STT service identifier (e.g., "deepgram", "openai") |
| `model` | TEXT | Model name override (optional) |
| `ttfb_seconds` | REAL | Time To Final Segment (TTFS) in seconds |
| `transcription` | TEXT | Full transcription text from STT service |
| `error` | TEXT | Error message if transcription failed (NULL on success) |
| `created_at` | TIMESTAMP | When benchmark was executed |

**Purpose:** Store raw benchmark results for latency and accuracy analysis. Each row represents one STT service's attempt to transcribe one sample.

**Populated by:** `run` command during benchmark execution. The `ttfb_seconds` field is populated by `MetricsCollector` observer, and `transcription` by `TranscriptionCollector`.

**Key characteristics:**
- One row per (sample_id, service_name, model) combination
- `error` is NULL for successful transcriptions
- `ttfb_seconds` measures from speech end (VAD) to final transcript receipt
- `--skip-existing` flag prevents duplicate entries

**Sources:** [README.md:212-221](), [docs/cli.md:56-111](), [docs/analysis.md:72-102](), Diagram 6 from high-level architecture

---

### ground_truths

Stores reference transcriptions used for WER calculation. Typically AI-generated with optional human review.

| Column | Type | Description |
|--------|------|-------------|
| `sample_id` | TEXT (PK/FK) | References `samples.sample_id` |
| `transcription` | TEXT | Current ground truth text (may be human-corrected) |
| `original_transcription` | TEXT | Original AI-generated text (preserved for audit trail) |
| `model` | TEXT | Model used for initial generation (e.g., "gemini-2.0-flash-exp") |
| `verified_by` | TEXT | Verification method: "ai", "human", or NULL |
| `verified_at` | TIMESTAMP | When human verification occurred (NULL if not verified) |
| `created_at` | TIMESTAMP | When ground truth was first generated |

**Purpose:** Provide reference transcriptions for semantic WER calculation. Supports both automated generation and human-in-the-loop quality assurance.

**Populated by:**
- `ground-truth` command (direct database insertion)
- `ground-truth import` command (from JSONL files with human corrections)
- `ground-truth edit` command (individual corrections)

**Key characteristics:**
- One row per sample (enforced by primary key)
- `original_transcription` is immutable (preserves AI baseline)
- `transcription` may be updated by human review
- `verified_by="human"` indicates manual approval or correction

**Sources:** [README.md:166-175](), [docs/cli.md:114-316](), Diagram 5 from high-level architecture

---

### wer_metrics

Stores semantic WER calculations comparing STT transcriptions to ground truth.

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER (PK) | Auto-increment primary key |
| `sample_id` | TEXT (FK) | References `samples.sample_id` |
| `service_name` | TEXT | STT service identifier |
| `model` | TEXT | Model name (matches `benchmark_results.model`) |
| `wer` | REAL | Word Error Rate as percentage (0.0-1.0) |
| `substitutions` | INTEGER | Count of word substitutions |
| `deletions` | INTEGER | Count of word deletions |
| `insertions` | INTEGER | Count of word insertions |
| `reference_words` | INTEGER | Total words in normalized reference |
| `normalized_reference` | TEXT | Normalized ground truth text |
| `normalized_hypothesis` | TEXT | Normalized STT transcription |
| `created_at` | TIMESTAMP | When WER was calculated |

**Purpose:** Store accuracy metrics for each STT transcription. Enables statistical analysis and service comparisons.

**Populated by:** `wer` command, which uses Claude to perform semantic comparison and error classification.

**Key characteristics:**
- One row per (sample_id, service_name, model) combination
- WER formula: `(substitutions + deletions + insertions) / reference_words`
- Normalized texts preserve only semantically relevant differences
- `--force-recalculate` flag deletes and recalculates metrics

**Sources:** [README.md:176-184](), [docs/cli.md:319-367](), [docs/analysis.md:125-154](), Diagram 7 from high-level architecture

---

### semantic_wer_traces

Stores full reasoning traces from Claude's semantic WER evaluation for debugging and transparency.

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER (PK) | Auto-increment primary key |
| `sample_id` | TEXT (FK) | References `samples.sample_id` |
| `service_name` | TEXT | STT service identifier |
| `model` | TEXT | Model name (matches `wer_metrics.model`) |
| `trace` | TEXT | Full Claude reasoning output (JSON or text) |
| `claude_model` | TEXT | Claude model used (e.g., "claude-3-5-sonnet") |
| `created_at` | TIMESTAMP | When trace was generated |

**Purpose:** Preserve Claude's step-by-step reasoning for WER calculations. Enables auditing and debugging of semantic comparisons.

**Populated by:** `wer` command alongside `wer_metrics` entries.

**Key characteristics:**
- Optional debugging table (may be empty if tracing disabled)
- Contains Claude's explanation of which differences were counted as errors
- Useful for understanding edge cases in semantic WER evaluation
- Large text field (can be several KB per sample)

**Sources:** [README.md:212-221](), Diagram 7 from high-level architecture

---

## Data Sources

### HuggingFace Datasets

The benchmark uses publicly available datasets hosted on HuggingFace:

| Dataset | Purpose | Content |
|---------|---------|---------|
| **pipecat-ai/smart-turn-data-v3.1-train** | Audio samples for benchmarking | 16kHz PCM audio files, 5-15 second conversational speech |
| **pipecat-ai/stt-benchmark-data** | Complete benchmark dataset | Audio samples + human-reviewed ground truth transcriptions |

**Audio characteristics:**
- Sample rate: 16kHz (required by most STT services)
- Format: PCM (raw audio, no compression)
- Duration: Typically 5-15 seconds per sample
- Content: Natural conversational speech from various speakers

**Accessing datasets:**
```bash
# Download from smart-turn-data-v3.1-train (default)
uv run stt-benchmark download --num-samples 100

# Downloads to: stt_benchmark_data/audio/
```

**Sources:** [README.md:243-250](), [docs/cli.md:24-53]()

---

### Dataset Index and Reproducibility

Each sample includes a `dataset_index` that references its position in the source HuggingFace dataset. This enables:

1. **Reproducibility** - Download the same samples across different runs using `--seed` and `--offset`
2. **Verification** - Providers can independently retrieve the same audio files from HuggingFace
3. **Traceability** - Link benchmark results back to source dataset metadata

```bash
# Reproducible download with seed
uv run stt-benchmark download --num-samples 100 --seed 42

# Incremental download (skip first 100, get next 100)
uv run stt-benchmark download --num-samples 100 --offset 100 --seed 42
```

**Sources:** [docs/cli.md:34-53]()

---

## File Storage Structure

### Directory Layout

```mermaid
graph TB
    subgraph "stt_benchmark_data/"
        DB1["results.db<br/>(SQLite production database)"]
        DB2["test_results.db<br/>(SQLite test database)"]
        
        subgraph "audio/"
            Audio1["sample_uuid1.pcm"]
            Audio2["sample_uuid2.pcm"]
            Audio3["..."]
        end
        
        subgraph "ground_truth_runs/"
            JSONL1["2026-01-20_14-30-00.jsonl<br/>(AI transcriptions)"]
            Notes1["2026-01-20_14-30-00_notes.jsonl<br/>(Human corrections)"]
            JSONL2["2026-01-19_10-15-00.jsonl"]
            Notes2["2026-01-19_10-15-00_notes.jsonl"]
        end
        
        Report1["validation_summary.txt<br/>(Generated by report --service)"]
        Report2["validation_full.csv<br/>(Generated by report --service)"]
    end
    
    Samples["samples table"] -.->|"audio_file_path references"| Audio1
    GTIterate["ground-truth iterate"] -->|"Creates"| JSONL1
    GTReview["ground-truth review"] -->|"Creates edits in"| Notes1
    GTImport["ground-truth import"] -->|"Reads from"| JSONL1
    GTImport -.->|"Auto-detects and merges"| Notes1
    
    ReportCmd["report --service deepgram"] -->|"Generates"| Report1
    ReportCmd -->|"Generates"| Report2
```

**Sources:** [README.md:203-210](), [docs/cli.md:158-221]()

---

### Audio Files Directory

**Location:** `stt_benchmark_data/audio/`

**Structure:**
```
stt_benchmark_data/audio/
├── f3464b75-8a21-4c89-b1e2-d3e8f7a6c9b2.pcm
├── a1b2c3d4-e5f6-7890-abcd-ef1234567890.pcm
└── ...
```

**File naming:** Each audio file is named by its `sample_id` (UUID or hash) with `.pcm` extension.

**File format:**
- Raw PCM audio (no container format)
- 16kHz sample rate
- 16-bit signed integer samples
- Single channel (mono)

**Storage characteristics:**
- Shared between production and test databases (referenced by path)
- Not deleted when database is reset
- Typically 80-240 KB per file (for 5-15 second samples)

**Sources:** [README.md:203-210](), [docs/analysis.md:46-50]()

---

### Ground Truth Runs Directory

**Location:** `stt_benchmark_data/ground_truth_runs/`

**Structure:**
```
stt_benchmark_data/ground_truth_runs/
├── 2026-01-20_14-30-00.jsonl              # AI transcriptions
├── 2026-01-20_14-30-00_notes.jsonl        # Human corrections (created by review)
├── 2026-01-19_10-15-00.jsonl
└── 2026-01-19_10-15-00_notes.jsonl
```

**JSONL file format:**

Each line is a JSON object with the following structure:

```json
{
  "sample_id": "f3464b75-8a21-4c89-b1e2-d3e8f7a6c9b2",
  "transcription": "Resume playing",
  "model": "gemini-2.0-flash-exp",
  "metadata": {
    "audio_duration": 1.5,
    "timestamp": "2026-01-20T14:30:05Z"
  }
}
```

**Notes file format:**

The `_notes.jsonl` sidecar file contains human corrections:

```json
{
  "sample_id": "f3464b75-8a21-4c89-b1e2-d3e8f7a6c9b2",
  "action": "edit",
  "corrected_text": "Resume playing",
  "original_text": "Resume play",
  "note": "Fixed missing word",
  "timestamp": "2026-01-20T15:45:12Z"
}
```

**Workflow:**
1. `ground-truth iterate` creates the main JSONL file
2. `ground-truth review` creates the `_notes.jsonl` sidecar file with corrections
3. `ground-truth import` automatically merges both files when importing

**Sources:** [docs/cli.md:158-221](), [README.md:203-210](), Diagram 5 from high-level architecture

---

### Report Output Files

**Location:** `stt_benchmark_data/` (configurable with `--output`)

**Generated files:**

| File | Command | Description |
|------|---------|-------------|
| `validation_summary.txt` | `report --service <name>` | Statistics, distribution, outlier analysis |
| `validation_full.csv` | `report --service <name>` | Per-sample data with all metrics |

**CSV file columns:**
- sample_id, dataset_index
- audio_duration_seconds
- ground_truth, transcription
- normalized_reference, normalized_hypothesis
- wer, substitutions, deletions, insertions, reference_words
- ttfb_seconds

**Sources:** [docs/cli.md:369-423](), [docs/analysis.md:176-198]()

---

## Database Access Patterns

### Common Queries

**Sample statistics:**
```sql
-- Total samples with ground truth
SELECT COUNT(*) FROM ground_truths;

-- Samples by service with results
SELECT service_name, COUNT(*) 
FROM benchmark_results 
WHERE error IS NULL 
GROUP BY service_name;
```

**WER analysis:**
```sql
-- Mean WER per service
SELECT service_name, 
       AVG(wer) as mean_wer,
       COUNT(*) as sample_count
FROM wer_metrics
GROUP BY service_name;

-- Worst samples for a service
SELECT sample_id, wer, reference_words
FROM wer_metrics
WHERE service_name = 'deepgram'
ORDER BY wer DESC
LIMIT 10;
```

**TTFS statistics:**
```sql
-- Percentile calculations
WITH ttfs_data AS (
  SELECT ttfb_seconds,
         ROW_NUMBER() OVER (ORDER BY ttfb_seconds) as rn,
         COUNT(*) OVER () as total
  FROM benchmark_results
  WHERE service_name = 'deepgram' AND error IS NULL
)
SELECT 
  (SELECT ttfb_seconds FROM ttfs_data WHERE rn = CAST(total * 0.50 AS INT)) as p50_median,
  (SELECT ttfb_seconds FROM ttfs_data WHERE rn = CAST(total * 0.95 AS INT)) as p95,
  (SELECT ttfb_seconds FROM ttfs_data WHERE rn = CAST(total * 0.99 AS INT)) as p99
FROM ttfs_data LIMIT 1;
```

**Sources:** [docs/analysis.md:305-343]()

---

### Data Integrity

**Primary key constraints:**
- `samples.sample_id` - Ensures unique samples
- `ground_truths.sample_id` - One ground truth per sample
- `wer_metrics.id` and `benchmark_results.id` - Allow multiple attempts per sample/service combination

**Foreign key relationships:**
- `benchmark_results.sample_id` → `samples.sample_id`
- `ground_truths.sample_id` → `samples.sample_id`
- `wer_metrics.sample_id` → `samples.sample_id`
- `semantic_wer_traces.sample_id` → `samples.sample_id`

**Orphaned records:**
The system does not use cascading deletes. If a sample is removed from the `samples` table, related records in other tables become orphaned but remain accessible for historical analysis.

**Sources:** Inferred from schema structure in [README.md:212-221]()

---

## Storage Considerations

### Disk Space Requirements

**Typical storage per 1000 samples:**
- Audio files: ~120 MB (assuming average 7 second duration)
- Database (results.db): ~5-10 MB
  - samples: ~50 KB
  - benchmark_results: ~2-3 MB (per service)
  - ground_truths: ~200 KB
  - wer_metrics: ~500 KB (per service)
  - semantic_wer_traces: ~1-2 MB (per service, if enabled)
- JSONL files: ~500 KB per iteration

**Example for full benchmark (1000 samples, 10 services):**
- Audio: 120 MB
- Database: 30-50 MB
- JSONL iterations: 2-5 MB
- **Total: ~150-175 MB**

### Backup and Export

**Database backup:**
```bash
# SQLite databases are single files
cp stt_benchmark_data/results.db stt_benchmark_data/results.db.backup

# Or use SQLite backup command
sqlite3 stt_benchmark_data/results.db ".backup stt_benchmark_data/results.db.backup"
```

**Export for archival:**
```bash
# Export specific service data
uv run stt-benchmark export -s deepgram -o ./archives/deepgram_2026-01-20

# Manual CSV export
sqlite3 -header -csv stt_benchmark_data/results.db \
  "SELECT * FROM benchmark_results" > benchmark_results.csv
```

**Sources:** [docs/cli.md:427-500](), [docs/analysis.md:346-363]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)

</details>



This page documents the SQLite database schema used by the STT Benchmark system. It covers the structure of all database tables, their relationships, and the dual-database architecture for production and test isolation.

For information about file storage organization (audio files, JSONL files), see [File Storage Structure](#8.3). For details on database abstraction classes and storage implementation, see [System Architecture](#10.2).

---

## Database Files

The system uses two separate SQLite database files for complete isolation between production benchmarks and testing:

| Database File | Location | Purpose |
|---------------|----------|---------|
| `results.db` | `stt_benchmark_data/results.db` | Production benchmark data |
| `test_results.db` | `stt_benchmark_data/test_results.db` | Test data (created with `--test` flag) |

Both databases use identical schemas. Audio files are stored on the filesystem and referenced by both databases through file paths, avoiding duplication.

**Sources:** [README.md:203-210]()

---

## Schema Overview

The database contains five tables that capture the complete benchmarking workflow:

```mermaid
erDiagram
    samples ||--o{ benchmark_results : "has many"
    samples ||--o| ground_truths : "has one"
    samples ||--o{ wer_metrics : "has many"
    samples ||--o{ semantic_wer_traces : "has many"
    ground_truths ||--o{ wer_metrics : "compared against"
    benchmark_results ||--|| wer_metrics : "evaluated as"
    wer_metrics ||--o| semantic_wer_traces : "has trace"
    
    samples {
        text sample_id PK "Unique identifier"
        text audio_file_path "Path to PCM audio file"
        text source "Dataset source identifier"
        float duration_seconds "Audio duration"
        text metadata "JSON metadata from source"
    }
    
    benchmark_results {
        integer id PK "Auto-increment primary key"
        text sample_id FK "References samples"
        text service_name "STT service name"
        float ttfb_seconds "Time to final segment"
        text transcription "STT output text"
        text error "Error message if failed"
        text timestamp "Benchmark execution time"
    }
    
    ground_truths {
        text sample_id PK "References samples"
        text transcription "Reference transcription"
        text normalized_transcription "Processed for WER"
        text source "Generation method"
        text metadata "JSONL run info if applicable"
        text timestamp "Creation time"
    }
    
    wer_metrics {
        integer id PK "Auto-increment primary key"
        text sample_id FK "References samples"
        text service_name "STT service evaluated"
        float wer "Word error rate percentage"
        integer substitutions "Substitution error count"
        integer deletions "Deletion error count"
        integer insertions "Insertion error count"
        integer reference_words "Total reference words"
        text timestamp "Calculation time"
    }
    
    semantic_wer_traces {
        integer id PK "Auto-increment primary key"
        text sample_id FK "References samples"
        text service_name "STT service evaluated"
        text reasoning "Claude reasoning trace"
        text timestamp "Evaluation time"
    }
```

**Diagram: Entity-Relationship Diagram for STT Benchmark Database**

**Sources:** [README.md:212-220](), [docs/analysis.md:306-342]()

---

## Table Schemas

### samples

Stores metadata for each audio sample in the benchmark dataset.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `sample_id` | TEXT | PRIMARY KEY | Unique identifier from source dataset |
| `audio_file_path` | TEXT | NOT NULL | Relative path to PCM audio file in `stt_benchmark_data/audio/` |
| `source` | TEXT | NOT NULL | Dataset identifier (e.g., `"pipecat-ai/smart-turn-data-v3.1-train"`) |
| `duration_seconds` | REAL | NOT NULL | Audio duration in seconds |
| `metadata` | TEXT | NULL | JSON-encoded source metadata (speaker info, original text, etc.) |

**Purpose:** Central registry of all audio samples available for benchmarking. Each sample must be registered here before benchmarks can be run. The `audio_file_path` references files on the filesystem that are shared between production and test databases.

**Example Data:**
```sql
sample_id: "smart-turn-v3.1-train-00142"
audio_file_path: "audio/smart-turn-v3.1-train-00142.pcm"
source: "pipecat-ai/smart-turn-data-v3.1-train"
duration_seconds: 8.3
metadata: '{"speaker": "male", "accent": "american"}'
```

**Sources:** [README.md:216](), [docs/analysis.md:46-49]()

---

### benchmark_results

Stores TTFS latency measurements and transcriptions from STT service benchmarks.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Internal row identifier |
| `sample_id` | TEXT | NOT NULL, FOREIGN KEY | References `samples.sample_id` |
| `service_name` | TEXT | NOT NULL | STT service name (e.g., `"deepgram"`, `"openai"`) |
| `ttfb_seconds` | REAL | NULL | TTFS latency in seconds (NULL if error occurred) |
| `transcription` | TEXT | NULL | Full STT transcription output (NULL if error occurred) |
| `error` | TEXT | NULL | Error message if benchmark failed (NULL on success) |
| `timestamp` | TEXT | NOT NULL | ISO 8601 timestamp of benchmark execution |

**Unique Constraint:** `(sample_id, service_name)` - Each service can only benchmark each sample once (unless re-run).

**Purpose:** Captures raw benchmark results including TTFS measurements and transcription outputs. The `ttfb_seconds` column stores Time To Final Segment, measured from VAD speech end to final transcript receipt. Failed benchmarks store error details in the `error` column with NULL values for metrics.

**Example Data:**
```sql
sample_id: "smart-turn-v3.1-train-00142"
service_name: "deepgram"
ttfb_seconds: 0.257
transcription: "I need to renew my driver's license before it expires next month."
error: NULL
timestamp: "2024-01-20T14:32:15.123456"
```

**Sources:** [README.md:217](), [docs/analysis.md:77-101]()

---

### ground_truths

Stores reference transcriptions used for WER evaluation, typically generated by Gemini.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `sample_id` | TEXT | PRIMARY KEY | References `samples.sample_id` |
| `transcription` | TEXT | NOT NULL | Original reference transcription |
| `normalized_transcription` | TEXT | NOT NULL | Normalized text for WER calculation |
| `source` | TEXT | NOT NULL | Generation method (`"gemini-direct"`, `"gemini-iterate"`, `"human-corrected"`) |
| `metadata` | TEXT | NULL | JSON metadata (JSONL run ID, correction notes, etc.) |
| `timestamp` | TEXT | NOT NULL | ISO 8601 timestamp of creation/import |

**Purpose:** Stores the "ground truth" transcriptions that STT outputs are compared against. The `normalized_transcription` is preprocessed for semantic WER evaluation (lowercase, normalized punctuation, etc.). The `source` field tracks provenance: direct Gemini generation, iterative review process, or human corrections.

**Example Data:**
```sql
sample_id: "smart-turn-v3.1-train-00142"
transcription: "I need to renew my driver's license before it expires next month."
normalized_transcription: "i need to renew my drivers license before it expires next month"
source: "human-corrected"
metadata: '{"run_id": "2024-01-20_14-30-00", "correction": "fixed possessive"}'
timestamp: "2024-01-20T15:45:00.000000"
```

**Sources:** [README.md:218](), [docs/analysis.md:105-123]()

---

### wer_metrics

Stores semantic WER calculations comparing STT transcriptions against ground truth.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Internal row identifier |
| `sample_id` | TEXT | NOT NULL, FOREIGN KEY | References `samples.sample_id` |
| `service_name` | TEXT | NOT NULL | STT service being evaluated |
| `wer` | REAL | NOT NULL | Word Error Rate as decimal (0.035 = 3.5%) |
| `substitutions` | INTEGER | NOT NULL | Number of substitution errors |
| `deletions` | INTEGER | NOT NULL | Number of deletion errors |
| `insertions` | INTEGER | NOT NULL | Number of insertion errors |
| `reference_words` | INTEGER | NOT NULL | Total words in ground truth |
| `timestamp` | TEXT | NOT NULL | ISO 8601 timestamp of WER calculation |

**Unique Constraint:** `(sample_id, service_name)` - One WER calculation per service per sample.

**Calculation Formula:**
```
WER = (substitutions + deletions + insertions) / reference_words
```

**Purpose:** Stores semantic WER metrics calculated by Claude comparing each STT transcription to ground truth. Unlike traditional WER, semantic WER ignores punctuation, capitalization, contractions, and other differences that don't affect meaning. The detailed error counts enable analysis of error types.

**Example Data:**
```sql
sample_id: "smart-turn-v3.1-train-00142"
service_name: "deepgram"
wer: 0.0
substitutions: 0
deletions: 0
insertions: 0
reference_words: 13
timestamp: "2024-01-20T16:00:00.000000"
```

**Sources:** [README.md:219](), [docs/analysis.md:125-153]()

---

### semantic_wer_traces

Stores full Claude reasoning traces for semantic WER evaluations, enabling debugging and transparency.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | INTEGER | PRIMARY KEY AUTOINCREMENT | Internal row identifier |
| `sample_id` | TEXT | NOT NULL, FOREIGN KEY | References `samples.sample_id` |
| `service_name` | TEXT | NOT NULL | STT service being evaluated |
| `reasoning` | TEXT | NOT NULL | Full Claude reasoning trace as JSON |
| `timestamp` | TEXT | NOT NULL | ISO 8601 timestamp of trace creation |

**Unique Constraint:** `(sample_id, service_name)` - One trace per WER calculation.

**Purpose:** Preserves Claude's complete reasoning process when evaluating semantic WER. This enables debugging unexpected WER scores, understanding what Claude considered errors vs non-errors, and auditing the semantic comparison logic. The `reasoning` field stores structured JSON with Claude's step-by-step analysis.

**Example Data:**
```sql
sample_id: "smart-turn-v3.1-train-00142"
service_name: "deepgram"
reasoning: '{"analysis": "Both transcriptions convey identical meaning...", "errors": []}'
timestamp: "2024-01-20T16:00:00.000000"
```

**Sources:** [README.md:220]()

---

## Database Architecture

The dual-database architecture provides complete isolation between production benchmarks and testing:

```mermaid
graph TB
    subgraph filesystem["File System (stt_benchmark_data/)"]
        audio["audio/<br/>*.pcm files<br/>(16kHz PCM audio)"]
        gt_runs["ground_truth_runs/<br/>*.jsonl files<br/>(iteration data)"]
    end
    
    subgraph prod_db["Production Database (results.db)"]
        prod_samples["samples table"]
        prod_bench["benchmark_results table"]
        prod_gt["ground_truths table"]
        prod_wer["wer_metrics table"]
        prod_traces["semantic_wer_traces table"]
    end
    
    subgraph test_db["Test Database (test_results.db)"]
        test_samples["samples table<br/>(copied from prod)"]
        test_bench["benchmark_results table"]
        test_gt["ground_truths table<br/>(import separately)"]
        test_wer["wer_metrics table"]
        test_traces["semantic_wer_traces table"]
    end
    
    subgraph cli["CLI Commands"]
        default_mode["Default Mode"]
        test_flag["--test Flag"]
    end
    
    default_mode -->|"read/write"| prod_db
    test_flag -->|"read/write"| test_db
    
    prod_samples -.->|"references paths"| audio
    test_samples -.->|"references paths"| audio
    
    prod_db -.->|"one-time copy<br/>(automatic)"| test_samples
    gt_runs -.->|"import command<br/>(manual)"| prod_gt
    gt_runs -.->|"import command<br/>(manual)"| test_gt
```

**Diagram: Dual-Database Architecture with Shared File Storage**

**Key Design Points:**

1. **Shared Audio Files:** Both databases reference the same PCM audio files on the filesystem. This avoids duplicating potentially large audio data.

2. **Automatic Sample Copy:** When `--test` flag is first used, samples are automatically copied from `results.db` to `test_results.db`. This ensures test benchmarks can access the same sample metadata.

3. **Manual Ground Truth Import:** Ground truth must be imported separately to the test database. This is a common source of confusion when test runs show missing WER data.

4. **Complete Isolation:** Test benchmarks, WER calculations, and ground truth updates never affect production data. This enables safe experimentation with new services, configurations, or Pipecat versions.

**Sources:** [README.md:203-210](), Diagram 3 from high-level architecture

---

## Data Flow Through Tables

The following diagram shows how data flows through the database tables during a complete benchmarking workflow:

```mermaid
graph LR
    subgraph "1. Download"
        download_cmd["download command"]
        samples_insert["INSERT into samples<br/>audio metadata"]
    end
    
    subgraph "2. Benchmark"
        run_cmd["run command"]
        bench_insert["INSERT into benchmark_results<br/>TTFS + transcription"]
    end
    
    subgraph "3. Ground Truth"
        gt_cmd["ground-truth command"]
        gt_insert["INSERT into ground_truths<br/>reference transcription"]
        gt_iterate["ground-truth iterate<br/>JSONL generation"]
        gt_import["ground-truth import<br/>from JSONL"]
    end
    
    subgraph "4. WER Calculation"
        wer_cmd["wer command"]
        wer_insert["INSERT into wer_metrics<br/>+ semantic_wer_traces"]
    end
    
    subgraph "5. Analysis"
        report_cmd["report command"]
        queries["SELECT with JOINs<br/>across all tables"]
    end
    
    download_cmd --> samples_insert
    samples_insert -->|"sample_id exists"| run_cmd
    run_cmd --> bench_insert
    
    samples_insert -->|"sample_id exists"| gt_cmd
    gt_cmd --> gt_insert
    gt_cmd -.->|"alternative path"| gt_iterate
    gt_iterate --> gt_import
    gt_import --> gt_insert
    
    bench_insert -->|"transcription"| wer_cmd
    gt_insert -->|"ground truth"| wer_cmd
    wer_cmd --> wer_insert
    
    samples_insert -->|"JOIN"| queries
    bench_insert -->|"JOIN"| queries
    gt_insert -->|"JOIN"| queries
    wer_insert -->|"JOIN"| queries
    report_cmd --> queries
```

**Diagram: Data Flow Through Database Tables During Benchmarking Workflow**

**Workflow Stages:**

1. **Download:** Registers audio samples in the `samples` table with file paths and metadata
2. **Benchmark:** Stores TTFS measurements and transcriptions in `benchmark_results` for each service
3. **Ground Truth:** Populates `ground_truths` either directly or via JSONL import workflow
4. **WER Calculation:** Compares `benchmark_results.transcription` against `ground_truths.transcription`, stores results in `wer_metrics` and traces in `semantic_wer_traces`
5. **Analysis:** Joins all tables to generate comparison reports and statistics

**Sources:** [docs/analysis.md:1-15](), Diagram 2 from high-level architecture

---

## Common Query Patterns

### Check Sample Coverage

```sql
-- Samples with benchmark results per service
SELECT 
    service_name, 
    COUNT(*) as samples,
    COUNT(CASE WHEN error IS NULL THEN 1 END) as successful,
    COUNT(CASE WHEN error IS NOT NULL THEN 1 END) as errors
FROM benchmark_results 
GROUP BY service_name;
```

### Verify Ground Truth Coverage

```sql
-- Samples missing ground truth
SELECT s.sample_id, s.audio_file_path
FROM samples s
LEFT JOIN ground_truths gt ON s.sample_id = gt.sample_id
WHERE gt.sample_id IS NULL;
```

### Calculate Service Statistics

```sql
-- WER and TTFS statistics per service
SELECT 
    br.service_name,
    AVG(wm.wer) * 100 as mean_wer_pct,
    AVG(br.ttfb_seconds) * 1000 as mean_ttfs_ms,
    COUNT(*) as sample_count
FROM benchmark_results br
JOIN wer_metrics wm ON br.sample_id = wm.sample_id 
    AND br.service_name = wm.service_name
WHERE br.error IS NULL
GROUP BY br.service_name;
```

### Find High-Error Samples

```sql
-- Samples with highest WER for a service
SELECT 
    wm.sample_id,
    s.duration_seconds,
    wm.wer * 100 as wer_pct,
    br.transcription,
    gt.transcription as ground_truth
FROM wer_metrics wm
JOIN samples s ON wm.sample_id = s.sample_id
JOIN benchmark_results br ON wm.sample_id = br.sample_id 
    AND wm.service_name = br.service_name
JOIN ground_truths gt ON wm.sample_id = gt.sample_id
WHERE wm.service_name = 'deepgram'
ORDER BY wm.wer DESC
LIMIT 10;
```

### Analyze Error Types

```sql
-- Distribution of error types for a service
SELECT 
    CASE 
        WHEN substitutions > 0 AND deletions = 0 AND insertions = 0 THEN 'substitution_only'
        WHEN deletions > 0 AND substitutions = 0 AND insertions = 0 THEN 'deletion_only'
        WHEN insertions > 0 AND substitutions = 0 AND deletions = 0 THEN 'insertion_only'
        ELSE 'mixed_errors'
    END as error_type,
    COUNT(*) as count,
    AVG(wer) * 100 as avg_wer_pct
FROM wer_metrics
WHERE service_name = 'deepgram' AND wer > 0
GROUP BY error_type;
```

**Direct Database Access:**

```bash
# Query production database
sqlite3 stt_benchmark_data/results.db "SELECT * FROM samples LIMIT 5;"

# Query test database
sqlite3 stt_benchmark_data/test_results.db "SELECT * FROM samples LIMIT 5;"

# Export to CSV
sqlite3 -header -csv stt_benchmark_data/results.db \
  "SELECT * FROM wer_metrics WHERE service_name='deepgram'" \
  > wer_results.csv
```

**Sources:** [docs/analysis.md:304-342]()

---

## Schema Migration and Versioning

The database schema does not currently implement formal migration versioning. All tables are created with the initial schema when the database is first accessed. If schema changes are needed:

1. Manual migration is required using SQL ALTER TABLE statements
2. Test database can be deleted and recreated from production samples
3. Ground truth and WER metrics would need recalculation after schema changes

For production use with schema changes, backup the database file before making modifications:

```bash
cp stt_benchmark_data/results.db stt_benchmark_data/results.db.backup
```

**Sources:** [README.md:203-210]()

---

# Page: Data Sources

# Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cli.md](docs/cli.md)
- [src/stt_benchmark/cli/download.py](src/stt_benchmark/cli/download.py)

</details>



This page documents the external data sources used by the STT Benchmark system, including HuggingFace datasets, audio format specifications, and the sample acquisition process. For information about how downloaded data is stored locally, see [File Storage Structure](#8.3). For database schema details, see [Database Schema](#8.1).

---

## Overview

The STT Benchmark system uses publicly available datasets hosted on HuggingFace to provide reproducible, high-quality audio samples for benchmarking speech-to-text services. The system sources audio from conversational datasets and generates reference transcriptions using AI models with human review.

---

## HuggingFace Datasets

The system uses two primary HuggingFace datasets:

| Dataset | Repository | Purpose | Contents |
|---------|-----------|---------|----------|
| **Audio Source** | `pipecat-ai/smart-turn-data-v3.1-train` | Audio sample acquisition | Conversational audio turns from voice agent interactions |
| **Benchmark Dataset** | `pipecat-ai/stt-benchmark-data` | Complete benchmark package | Audio samples + ground truth transcriptions + metadata |

### smart-turn-data-v3.1-train

This dataset serves as the primary source for audio samples used in benchmarking. The dataset contains conversational audio turns representative of real-world voice agent interactions.

**Key characteristics:**
- Conversational speech patterns
- Variable audio durations (0-20+ seconds)
- Natural turn-taking dynamics
- Diverse speakers and acoustic conditions

The `download` command fetches samples from this dataset using configurable parameters for reproducible sample selection.

Sources: [README.md:6-7](), [README.md:245-249](), [src/stt_benchmark/cli/download.py:39]()

### stt-benchmark-data

This dataset contains the complete benchmark package, including both audio samples and verified ground truth transcriptions. Ground truth transcriptions are generated using Google Gemini and undergo human review for quality assurance.

**Contents:**
- Audio samples (16kHz PCM format)
- Ground truth transcriptions
- Sample metadata (duration, dataset index)
- Verification metadata (reviewer, timestamp)

This dataset enables researchers to reproduce benchmark results or extend the analysis without re-generating ground truth.

Sources: [README.md:245-249]()

---

## Dataset Configuration

### Dataset Selection

The dataset name is configured through the system configuration. The default dataset is specified in the configuration module:

```
config.dataset_name = "pipecat-ai/smart-turn-data-v3.1-train"
```

The `download` command uses this configuration to determine which HuggingFace dataset to fetch samples from.

Sources: [src/stt_benchmark/cli/download.py:42-48]()

### Sample Selection Parameters

The `download` command supports multiple parameters for controlling sample selection:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `--num-samples` / `-n` | int | 100 | Number of samples to download |
| `--seed` / `-s` | int | 42 | Random seed for reproducible selection |
| `--offset` / `-o` | int | 0 | Skip N samples (for incremental downloads) |
| `--min-duration` | float | - | Minimum audio duration (seconds) |
| `--max-duration` | float | - | Maximum audio duration (seconds) |

**Reproducibility:** The `seed` parameter ensures that multiple users downloading the same number of samples will receive identical samples, enabling reproducible benchmark results.

**Incremental Downloads:** The `offset` parameter allows downloading samples in batches without duplication. For example, download samples 0-99, then 100-199, etc.

Sources: [src/stt_benchmark/cli/download.py:16-36]()

---

## Audio Format Requirements

All audio samples are converted to a standardized format before benchmarking:

### Format Specification

| Property | Value | Rationale |
|----------|-------|-----------|
| **Sample Rate** | 16kHz | Standard for STT services; balances quality and bandwidth |
| **Encoding** | PCM (Linear) | Uncompressed format for accurate timing measurements |
| **Channels** | Mono | Voice agent audio is typically single-channel |
| **Bit Depth** | 16-bit | Standard audio quality |

### Why 16kHz PCM?

The 16kHz sample rate is industry-standard for speech recognition:
- Sufficient for capturing voice frequencies (speech bandwidth ~0-8kHz)
- Supported by all STT service APIs
- Reduces file size compared to 44.1kHz/48kHz
- Enables real-time processing on moderate hardware

PCM encoding is required for:
- Accurate TTFS measurements (no codec latency)
- Frame-level timing precision
- Consistent behavior across services

Sources: [README.md:98-127](), [src/stt_benchmark/cli/download.py:37-41]()

---

## Data Acquisition Workflow

**Diagram: Dataset Download and Preparation Pipeline**

```mermaid
graph TB
    subgraph "External Source"
        HF["HuggingFace Hub<br/>smart-turn-data-v3.1-train"]
    end
    
    subgraph "download Command"
        CLI["download CLI<br/>src/stt_benchmark/cli/download.py"]
        Config["get_config()<br/>Load dataset name and paths"]
    end
    
    subgraph "DatasetDownloader"
        Downloader["DatasetDownloader<br/>src/stt_benchmark/dataset/downloader.py"]
        Selection["Sample Selection<br/>seed, offset, filters"]
        Conversion["Audio Conversion<br/>16kHz PCM"]
        Metadata["Metadata Extraction<br/>duration, index"]
    end
    
    subgraph "Local Storage"
        AudioFiles["audio/<br/>PCM files"]
        DB["results.db<br/>samples table"]
    end
    
    CLI --> Config
    Config --> Downloader
    HF --> Downloader
    
    Downloader --> Selection
    Selection --> Conversion
    Conversion --> Metadata
    
    Metadata --> AudioFiles
    Metadata --> DB
    
    DB -.->|"Records"| SampleRecord["sample_id<br/>dataset_index<br/>audio_path<br/>duration_seconds<br/>created_at"]
```

Sources: [src/stt_benchmark/cli/download.py:51-93]()

### Download Process Steps

1. **Configuration Loading**: The command reads `dataset_name` from system configuration
2. **Dataset Connection**: Connects to HuggingFace Hub and loads the specified dataset
3. **Sample Selection**: Applies seed, offset, and duration filters to select samples
4. **Audio Download**: Fetches raw audio data from HuggingFace
5. **Format Conversion**: Converts audio to 16kHz PCM mono format
6. **Storage**: Saves audio files to `stt_benchmark_data/audio/`
7. **Database Registration**: Inserts sample metadata into `samples` table

Sources: [src/stt_benchmark/cli/download.py:51-73]()

### Progress Tracking

The download command provides real-time progress feedback:

```
STT Benchmark - Download Dataset

Dataset: pipecat-ai/smart-turn-data-v3.1-train
Samples: 100
Seed: 42
Offset: 0
Output: ./stt_benchmark_data/audio

Downloading... ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100/100 0:00:45

✓ Downloaded 100 samples

Duration Distribution:
  0-2s:      25 samples
  2-5s:      45 samples
  5-10s:     20 samples
  10s+:      10 samples
```

Sources: [src/stt_benchmark/cli/download.py:58-88]()

---

## Sample Metadata

Each downloaded sample is registered in the `samples` table with comprehensive metadata:

| Field | Type | Description |
|-------|------|-------------|
| `sample_id` | TEXT | Unique identifier (UUID) |
| `dataset_name` | TEXT | Source dataset identifier |
| `dataset_index` | INTEGER | Index in source dataset |
| `audio_path` | TEXT | Relative path to PCM file |
| `duration_seconds` | REAL | Audio duration |
| `created_at` | TEXT | Download timestamp (ISO 8601) |

This metadata enables:
- Sample traceability back to source dataset
- Duration-based filtering for analysis
- Reproducible benchmark runs
- Export verification for providers

For complete database schema, see [Database Schema](#8.1).

Sources: [README.md:214-221]()

---

## Duration Distribution Analysis

The download command automatically analyzes the duration distribution of downloaded samples:

**Diagram: Duration Bucketing Logic**

```mermaid
graph LR
    Samples["Downloaded Samples"] --> Durations["Extract Durations"]
    Durations --> Bucket1["< 2s<br/>Short utterances"]
    Durations --> Bucket2["2-5s<br/>Medium utterances"]
    Durations --> Bucket3["5-10s<br/>Long utterances"]
    Durations --> Bucket4[">= 10s<br/>Very long utterances"]
    
    Bucket1 --> Display["Console Output<br/>Distribution Summary"]
    Bucket2 --> Display
    Bucket3 --> Display
    Bucket4 --> Display
```

Sources: [src/stt_benchmark/cli/download.py:76-88]()

### Duration Buckets

| Bucket | Range | Typical Content |
|--------|-------|-----------------|
| **Short** | 0-2s | Quick responses, single words |
| **Medium** | 2-5s | Typical conversational turns |
| **Long** | 5-10s | Extended utterances |
| **Very Long** | 10s+ | Monologues, complex queries |

Duration distribution is important for understanding:
- TTFS characteristics vary by duration
- Service performance patterns across utterance lengths
- Dataset balance and representativeness

Statistical analysis later breaks down TTFS by duration bucket. See [Statistical Analysis](#7.2) for details.

Sources: [src/stt_benchmark/cli/download.py:76-88]()

---

## Dataset Integration Workflow

**Diagram: Data Source to Benchmark Pipeline**

```mermaid
graph TB
    subgraph "External Data Sources"
        HF1["HuggingFace<br/>smart-turn-data-v3.1-train<br/>(audio source)"]
        HF2["HuggingFace<br/>stt-benchmark-data<br/>(complete benchmark)"]
    end
    
    subgraph "Acquisition Methods"
        Method1["download command<br/>Fetch and convert audio"]
        Method2["Direct Use<br/>Pre-verified dataset"]
    end
    
    subgraph "Local Storage Layer"
        Audio["audio/<br/>16kHz PCM files"]
        DB["results.db<br/>samples table"]
    end
    
    subgraph "Benchmark Workflow"
        Run["run command<br/>Measure TTFS"]
        GT["ground-truth command<br/>Generate references"]
        WER["wer command<br/>Calculate accuracy"]
    end
    
    HF1 --> Method1
    HF2 --> Method2
    
    Method1 --> Audio
    Method1 --> DB
    Method2 --> Audio
    Method2 --> DB
    
    Audio --> Run
    DB --> Run
    Audio --> GT
    DB --> GT
    
    Run --> WER
    GT --> WER
```

Sources: [README.md:57-76](), [README.md:245-249]()

### Two Usage Patterns

**Pattern 1: Generate Your Own Benchmark**
1. Download audio samples using `download` command
2. Run benchmarks with `run` command
3. Generate ground truth with `ground-truth` command
4. Calculate WER with `wer` command

**Pattern 2: Use Pre-Verified Benchmark**
1. Download complete dataset from `pipecat-ai/stt-benchmark-data`
2. Audio samples already in correct format
3. Ground truth already verified
4. Immediately run benchmarks or analysis

Sources: [README.md:57-76]()

---

## Sample Selection Examples

### Basic Download

```bash
# Download 100 samples with default seed
uv run stt-benchmark download --num-samples 100
```

### Reproducible Selection

```bash
# Two users with same seed get identical samples
uv run stt-benchmark download --num-samples 100 --seed 42
```

### Duration Filtering

```bash
# Focus on medium-length utterances
uv run stt-benchmark download \
  --num-samples 500 \
  --min-duration 2 \
  --max-duration 10
```

### Incremental Downloads

```bash
# First batch: samples 0-99
uv run stt-benchmark download --num-samples 100 --offset 0

# Second batch: samples 100-199
uv run stt-benchmark download --num-samples 100 --offset 100

# Third batch: samples 200-299
uv run stt-benchmark download --num-samples 100 --offset 200
```

Sources: [docs/cli.md:24-53]()

---

## Data Source Traceability

Every sample maintains traceability to its source:

| Traceability Field | Purpose |
|-------------------|---------|
| `dataset_name` | Identifies source dataset (e.g., "pipecat-ai/smart-turn-data-v3.1-train") |
| `dataset_index` | Index within source dataset for lookup |
| `sample_id` | Unique identifier for cross-reference |
| `created_at` | Download timestamp for audit trail |

This enables:
- **Verification**: Providers can verify results against source dataset
- **Reproducibility**: Researchers can identify exact samples used
- **Export**: The `export` command includes dataset index for provider verification
- **Debugging**: Issues can be traced back to source data

For export functionality, see [Provider Verification](#9.2).

Sources: [README.md:474-489](), [docs/cli.md:429-500]()

---

## Custom Dataset Support

The system architecture supports using custom datasets as audio sources. For instructions on creating and packaging custom audio datasets in HuggingFace format, see [Creating Custom Datasets](#10.1).

**Requirements for custom datasets:**
- Audio files in any format supported by common libraries (WAV, MP3, FLAC, etc.)
- Consistent sample rate (will be converted to 16kHz)
- Metadata including duration
- HuggingFace dataset format

Sources: [README.md:245-249]()

---

# Page: File Storage Structure

# File Storage Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)

</details>



This page documents the organization of the `stt_benchmark_data/` directory, which serves as the persistent storage layer for all benchmark data, audio samples, database files, and generated reports. For information about the database schema and table structures, see [Database Schema](#8.1). For details on data sources and datasets, see [Data Sources](#8.2).

## Purpose and Scope

The STT Benchmark system stores all persistent data in a single top-level directory that is excluded from version control. This page covers:
- Directory structure and subdirectory purposes
- File naming conventions and organization
- Database file locations and isolation strategy
- Audio file storage and referencing
- Ground truth iteration JSONL files
- Generated report outputs

---

## Root Directory Structure

All benchmark data is stored in a single directory created at the repository root:

```
stt_benchmark_data/
├── audio/                      # PCM audio files (16kHz, mono)
├── ground_truth_runs/          # JSONL iteration files with timestamps
├── results.db                  # Production SQLite database
├── test_results.db             # Test/development SQLite database
├── validation_summary.txt      # Generated service reports
└── validation_full.csv         # Per-sample validation data
```

### Directory Creation

```mermaid
graph TB
    subgraph "CLI Commands"
        Download["download command"]
        Run["run command"]
        GroundTruth["ground-truth command"]
        Report["report command"]
    end
    
    subgraph "File System - stt_benchmark_data/"
        Root["stt_benchmark_data/"]
        Audio["audio/"]
        GTRuns["ground_truth_runs/"]
        ProdDB["results.db"]
        TestDB["test_results.db"]
        Summary["validation_summary.txt"]
        FullCSV["validation_full.csv"]
    end
    
    Download -->|"Creates if missing"| Root
    Download -->|"Creates subdirectory"| Audio
    
    Run -->|"Creates if missing"| ProdDB
    Run -->|"Creates with --test"| TestDB
    
    GroundTruth -->|"iterate creates"| GTRuns
    
    Report -->|"Writes reports"| Summary
    Report -->|"Writes CSV"| FullCSV
    
    style Root fill:#f9f9f9
    style ProdDB fill:#ffe1e1
    style TestDB fill:#e1f5ff
```

**Directory Creation:**  The root `stt_benchmark_data/` directory is created automatically by the first CLI command that requires storage. The directory is listed in `.gitignore` [.gitignore:53]() to prevent benchmark data from being committed to version control.

**Sources:** [.gitignore:53](), [README.md:203-210]()

---

## Audio Storage (`audio/`)

### File Format and Naming

Audio files are stored as 16kHz mono PCM WAV files. Each file is named using its unique sample identifier:

```
stt_benchmark_data/audio/
├── sample_001.wav
├── sample_002.wav
├── sample_003.wav
└── ...
```

### Storage Characteristics

```mermaid
graph LR
    subgraph "Dataset Download"
        HF["HuggingFace Dataset<br/>pipecat-ai/smart-turn-data"]
        Downloader["DatasetDownloader"]
    end
    
    subgraph "Audio Processing"
        Convert["Convert to 16kHz PCM"]
        Save["Save to audio/"]
    end
    
    subgraph "Database References"
        SamplesTable["samples table<br/>• sample_id<br/>• file_path<br/>• duration_seconds"]
    end
    
    subgraph "Consumers"
        BenchmarkRunner["BenchmarkRunner<br/>Reads for TTFS tests"]
        GeminiTranscriber["GeminiTranscriber<br/>Reads for ground truth"]
    end
    
    HF -->|"Streaming download"| Downloader
    Downloader --> Convert
    Convert --> Save
    Save -->|"Registers metadata"| SamplesTable
    
    SamplesTable -->|"file_path reference"| BenchmarkRunner
    SamplesTable -->|"file_path reference"| GeminiTranscriber
    
    style Save fill:#e1f5ff
    style SamplesTable fill:#ffe1e1
```

**File Properties:**
- **Format**: WAV (PCM 16-bit)
- **Sample Rate**: 16,000 Hz
- **Channels**: Mono
- **Duration**: Typically 5-15 seconds per file
- **Naming**: `sample_{id}.wav` where `{id}` is zero-padded integer

**Shared Storage:** Audio files are stored once and referenced by both production and test databases. This design avoids duplicating potentially gigabytes of audio data. The `samples` table contains the relative `file_path` that points to these shared files.

**Sources:** [README.md:203-210](), [docs/analysis.md:38-49]()

---

## Database Files

### Dual-Database Architecture

The system maintains two separate SQLite database files for complete isolation between production and test environments:

```mermaid
graph TB
    subgraph "Production Environment"
        ProdCLI["CLI Commands<br/>(default mode)"]
        ProdDB["results.db"]
    end
    
    subgraph "Test Environment"
        TestCLI["CLI Commands<br/>(--test flag)"]
        TestDB["test_results.db"]
    end
    
    subgraph "Shared Storage"
        AudioFiles["audio/<br/>Shared WAV files"]
    end
    
    ProdCLI -->|"Read/Write"| ProdDB
    TestCLI -->|"Read/Write"| TestDB
    
    ProdDB -.->|"References via file_path"| AudioFiles
    TestDB -.->|"References via file_path"| AudioFiles
    
    ProdDB -.->|"One-time sample copy"| TestDB
    
    style ProdDB fill:#ffe1e1
    style TestDB fill:#e1f5ff
    style AudioFiles fill:#f9f9f9
```

### results.db (Production Database)

**Location:** `stt_benchmark_data/results.db`

**Purpose:** Primary database for production benchmarks and analysis. Contains all samples, benchmark results, ground truths, and WER metrics for production use.

**Tables:**
- `samples` - Audio sample metadata
- `benchmark_results` - TTFS measurements and transcriptions
- `ground_truths` - Reference transcriptions from Gemini
- `wer_metrics` - Semantic WER calculations from Claude
- `semantic_wer_traces` - Full Claude reasoning traces

**Created By:** Any CLI command in default mode (no `--test` flag)

### test_results.db (Test Database)

**Location:** `stt_benchmark_data/test_results.db`

**Purpose:** Isolated database for testing and experimentation. Allows developers to test service configurations, Pipecat version upgrades, or WER calculation changes without affecting production data.

**Tables:** Identical schema to `results.db`

**Created By:** Any CLI command with `--test` flag

**Sample Copy Strategy:** When first using `--test`, samples are automatically copied from `results.db`. However, ground truth must be imported separately using `ground-truth import --test`.

**Sources:** [README.md:206]()

---

## Ground Truth Runs (`ground_truth_runs/`)

### JSONL Iteration Files

The `ground_truth_runs/` directory stores timestamped JSONL files created by the iterative ground truth workflow:

```
stt_benchmark_data/ground_truth_runs/
├── 2026-01-20_14-30-00.jsonl
├── 2026-01-20_14-30-00_notes.jsonl
├── 2026-01-21_09-15-30.jsonl
└── 2026-01-21_09-15-30_notes.jsonl
```

### File Types and Purposes

```mermaid
graph TB
    subgraph "Ground Truth Iterate Command"
        Iterate["ground-truth iterate"]
        Gemini["GeminiTranscriber"]
    end
    
    subgraph "Generated Files"
        MainJSONL["YYYY-MM-DD_HH-MM-SS.jsonl<br/>Original AI transcriptions"]
        NotesJSONL["YYYY-MM-DD_HH-MM-SS_notes.jsonl<br/>Human corrections"]
    end
    
    subgraph "Review Workflow"
        List["ground-truth list"]
        Review["ground-truth review <run_id>"]
        Play["[p] Play audio"]
        Approve["[a] Approve"]
        Edit["[e] Edit text"]
        Note["[n] Flag for review"]
    end
    
    subgraph "Import to Database"
        Import["ground-truth import <file>"]
        Merge["Merge corrections<br/>from _notes.jsonl"]
        DB["ground_truths table"]
    end
    
    Iterate --> Gemini
    Gemini -->|"Writes AI transcriptions"| MainJSONL
    
    List -->|"Scans directory"| MainJSONL
    Review -->|"Reads"| MainJSONL
    Review --> Play
    Review --> Approve
    Review --> Edit
    Review --> Note
    
    Edit -->|"Writes corrections"| NotesJSONL
    Note -->|"Writes flags"| NotesJSONL
    
    Import -->|"Reads"| MainJSONL
    Import -->|"Auto-detects"| NotesJSONL
    Merge --> DB
    
    style MainJSONL fill:#e1f5ff
    style NotesJSONL fill:#fff4e1
    style DB fill:#ffe1e1
```

### JSONL File Format

**Main File (`YYYY-MM-DD_HH-MM-SS.jsonl`):**
Each line contains a JSON object with:
- `sample_id` - Unique sample identifier
- `transcription` - AI-generated transcription from Gemini
- `timestamp` - When transcription was generated
- `model` - AI model used (e.g., "gemini-2.0-flash-exp")

**Notes File (`YYYY-MM-DD_HH-MM-SS_notes.jsonl`):**
Created during human review, containing:
- `sample_id` - Sample being corrected
- `corrected_transcription` - Human-edited text (if edited)
- `note` - Review flag or comment (if noted)
- `action` - Action taken (e.g., "edit", "note", "approve")

### Naming Convention

**Pattern:** `YYYY-MM-DD_HH-MM-SS.jsonl`
- Timestamp uses local time when iteration was started
- Sidecar notes file appends `_notes` before extension
- Run ID used in commands matches the timestamp portion (e.g., `2026-01-20_14-30-00`)

**Sources:** [README.md:207]()

---

## Generated Report Files

### Validation Summary

**Location:** `stt_benchmark_data/validation_summary.txt`

**Created By:** `report --service <service_name>`

**Contents:**
- Service-specific statistics
- WER distribution (mean, median, percentiles)
- TTFS distribution (median, P95, P99)
- Worst-performing samples with transcription comparison
- Error rate analysis

### Validation Full CSV

**Location:** `stt_benchmark_data/validation_full.csv`

**Created By:** `report --service <service_name>`

**Contents:** Per-sample detailed data including:
- Sample ID and duration
- Ground truth transcription
- Service transcription
- WER score
- TTFS measurement
- Individual error counts (substitutions, deletions, insertions)

**Usage:** Enables external analysis tools, spreadsheet import, or custom reporting scripts.

**Sources:** [docs/analysis.md:182-185](), [docs/analysis.md:350-354]()

---

## Storage Lifecycle and Command Flow

```mermaid
stateDiagram-v2
    [*] --> EmptyDirectory: "First CLI command"
    
    EmptyDirectory --> AudioDownloaded: "download command"
    
    state AudioDownloaded {
        [*] --> AudioFiles: "Creates audio/*.wav"
        AudioFiles --> SamplesTable: "Registers in samples table"
    }
    
    AudioDownloaded --> Benchmarked: "run command"
    
    state Benchmarked {
        [*] --> BenchmarkResults: "Writes benchmark_results table"
    }
    
    Benchmarked --> GroundTruthGenerated: "ground-truth command (direct)"
    Benchmarked --> GroundTruthIteration: "ground-truth iterate"
    
    state GroundTruthIteration {
        [*] --> JSONLFiles: "Creates ground_truth_runs/*.jsonl"
        JSONLFiles --> Reviewed: "ground-truth review"
        Reviewed --> NotesJSONL: "Creates *_notes.jsonl"
        NotesJSONL --> Imported: "ground-truth import"
        Imported --> GTTable: "Writes ground_truths table"
    }
    
    state GroundTruthGenerated {
        [*] --> GTTable: "Direct write to ground_truths table"
    }
    
    GroundTruthGenerated --> WERCalculated: "wer command"
    GroundTruthIteration --> WERCalculated: "wer command"
    
    state WERCalculated {
        [*] --> WERMetrics: "Writes wer_metrics table"
        WERMetrics --> SemanticTraces: "Writes semantic_wer_traces table"
    }
    
    WERCalculated --> ReportsGenerated: "report command"
    
    state ReportsGenerated {
        [*] --> SummaryTXT: "Creates validation_summary.txt"
        SummaryTXT --> FullCSV: "Creates validation_full.csv"
    }
    
    ReportsGenerated --> [*]
```

**Key Storage Events:**

1. **Download Phase:** Creates `audio/` directory and WAV files, populates `samples` table
2. **Benchmark Phase:** Writes to `benchmark_results` table for each service
3. **Ground Truth Phase:** Either direct database write OR JSONL file creation
4. **Review Phase:** Creates `_notes.jsonl` sidecar files with corrections
5. **Import Phase:** Merges JSONL files into `ground_truths` table
6. **WER Phase:** Writes `wer_metrics` and `semantic_wer_traces` tables
7. **Report Phase:** Generates TXT and CSV output files

**Sources:** [README.md:203-210](), [docs/analysis.md:1-396]()

---

## File Naming Conventions

### Audio Files

**Pattern:** `sample_{id}.wav`
- `{id}` is zero-padded integer (e.g., `sample_001.wav`, `sample_042.wav`)
- Matches `sample_id` in database tables
- Always in `audio/` subdirectory

### Database Files

**Pattern:** Fixed filenames
- `results.db` - Production database (default)
- `test_results.db` - Test database (with `--test` flag)
- Located in root of `stt_benchmark_data/`

### Ground Truth Runs

**Pattern:** `YYYY-MM-DD_HH-MM-SS.jsonl`
- Uses local timezone timestamp
- Sidecar notes: `YYYY-MM-DD_HH-MM-SS_notes.jsonl`
- Located in `ground_truth_runs/` subdirectory

### Report Files

**Pattern:** Fixed filenames
- `validation_summary.txt` - Text report for specific service
- `validation_full.csv` - CSV export for specific service
- Overwritten each time `report --service` is run

**Sources:** [README.md:203-210]()

---

## Test Environment Isolation Strategy

### Separate Database Principle

```mermaid
graph TB
    subgraph "Production Data"
        ProdCommands["CLI Commands<br/>(no --test flag)"]
        ProdDB["results.db"]
        ProdSamples["samples"]
        ProdBenchmark["benchmark_results"]
        ProdGT["ground_truths"]
        ProdWER["wer_metrics"]
        
        ProdCommands --> ProdDB
        ProdDB --> ProdSamples
        ProdDB --> ProdBenchmark
        ProdDB --> ProdGT
        ProdDB --> ProdWER
    end
    
    subgraph "Test Data"
        TestCommands["CLI Commands<br/>(--test flag)"]
        TestDB["test_results.db"]
        TestSamples["samples<br/>(copied from prod)"]
        TestBenchmark["benchmark_results<br/>(empty initially)"]
        TestGT["ground_truths<br/>(must import manually)"]
        TestWER["wer_metrics<br/>(empty initially)"]
        
        TestCommands --> TestDB
        TestDB --> TestSamples
        TestDB --> TestBenchmark
        TestDB --> TestGT
        TestDB --> TestWER
    end
    
    subgraph "Shared Resources"
        AudioShared["audio/<br/>Shared by both DBs"]
        GTRuns["ground_truth_runs/<br/>Can import to either DB"]
    end
    
    ProdSamples -.->|"One-time copy on first --test"| TestSamples
    
    ProdDB -.->|"References"| AudioShared
    TestDB -.->|"References"| AudioShared
    
    GTRuns -.->|"Can import"| ProdGT
    GTRuns -.->|"Can import"| TestGT
    
    style ProdDB fill:#ffe1e1
    style TestDB fill:#e1f5ff
    style AudioShared fill:#f9f9f9
```

### Isolation Guarantees

**Never Modified:**
- Production database (`results.db`) is never touched when using `--test` flag
- Test database (`test_results.db`) is never touched in default mode

**Shared Resources:**
- Audio files in `audio/` are read-only shared resources
- JSONL files in `ground_truth_runs/` can be imported to either database

**Initial Test Setup:**
- First `--test` command automatically copies `samples` table from production
- Ground truth must be explicitly imported: `ground-truth import <file> --test`
- This is a common source of confusion when test WER shows no data

**Use Cases:**
- Test new service configurations safely
- Validate Pipecat version upgrades
- Experiment with WER calculation changes
- Develop new features without affecting production benchmarks

**Sources:** [README.md:206]()

---

## Storage Size Considerations

### Typical Storage Requirements

**Per 1000 Samples:**
- Audio files (`audio/`): ~100-200 MB (depends on average duration)
- Database (`results.db`): ~5-10 MB per service benchmarked
- Ground truth runs: ~500 KB per iteration
- Test database: Similar to production database if fully populated

**Growth Patterns:**
- Audio storage grows linearly with sample count
- Database size grows with: (samples × services × benchmarks)
- JSONL files are typically kept for audit trail, rarely deleted
- Report files (TXT/CSV) are small and overwritten

### Cleanup Strategies

**Safe to Delete:**
- `validation_summary.txt` and `validation_full.csv` (regenerated by `report`)
- Old JSONL runs after importing to database
- `test_results.db` when not actively testing

**Never Delete:**
- `audio/` files (referenced by database, expensive to re-download)
- `results.db` (contains all production benchmark data)

**Partial Cleanup:**
- Delete specific JSONL runs: `rm stt_benchmark_data/ground_truth_runs/2026-01-20_*`
- Vacuum database: `sqlite3 results.db "VACUUM;"`

**Sources:** [README.md:203-210](), [.gitignore:53]()

---

# Page: Supported STT Services

# Supported STT Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a comprehensive reference for all STT (Speech-to-Text) services supported by the benchmark system. It covers service configuration, API key requirements, and provider-specific integration details.

For information about running benchmarks against these services, see [run](#3.2). For information about analyzing results across services, see [report](#3.5). For details on how the system integrates with external STT APIs, see [System Architecture](#10.2).

## Overview

The STT Benchmark system supports 20+ commercial and open-source STT providers through integration with the [pipecat-ai](https://github.com/pipecat-ai/pipecat) framework. Pipecat provides a unified abstraction layer that standardizes interactions with diverse STT APIs, enabling the benchmark to measure TTFS (Time To Final Segment) latency and transcription quality consistently across all providers.

**Key Architecture Points:**
- All STT services are accessed through pipecat-ai's `STTService` abstraction
- Each service is installed as an optional dependency in the pipecat-ai package
- Configuration is managed through environment variables in `.env`
- The system measures the same metrics (TTFS, transcription accuracy) regardless of provider implementation details

**Sources:** [README.md:145-149](), [pyproject.toml:24]()

## Service List & Configuration

### Complete Service Reference Table

The following table lists all supported STT services, their required configuration, and integration status:

| Service Name | Provider | Required Environment Variables | Notes |
|-------------|----------|-------------------------------|-------|
| `assemblyai` | AssemblyAI | `ASSEMBLYAI_API_KEY` | Real-time streaming STT |
| `aws` | Amazon Web Services | `AWS_ACCESS_KEY_ID`<br>`AWS_SECRET_ACCESS_KEY`<br>`AWS_REGION` | AWS Transcribe service |
| `azure` | Microsoft Azure | `AZURE_SPEECH_API_KEY`<br>`AZURE_SPEECH_REGION` | Azure Speech Service |
| `cartesia` | Cartesia | `CARTESIA_API_KEY` | Streaming STT service |
| `deepgram` | Deepgram | `DEEPGRAM_API_KEY` | Nova-2 model (default) |
| `deepgram_flux` | Deepgram | `DEEPGRAM_API_KEY` | Flux model variant |
| `elevenlabs` | ElevenLabs | `ELEVENLABS_API_KEY` | Streaming transcription |
| `fal` | Fal.ai | `FAL_KEY` | Open-source model hosting |
| `gladia` | Gladia | `GLADIA_API_KEY`<br>`GLADIA_REGION` | Real-time STT API |
| `google` | Google Cloud | `GOOGLE_APPLICATION_CREDENTIALS`<br>`GOOGLE_LOCATION` | Google Cloud Speech-to-Text |
| `gradium` | Gradium | `GRADIUM_API_KEY`<br>`GRADIUM_BASE_URL` | Custom deployment support |
| `groq` | Groq | `GROQ_API_KEY` | Whisper on Groq infrastructure |
| `hathora` | Hathora | `HATHORA_API_KEY` | Gaming-focused STT |
| `nvidia` | NVIDIA | `NVIDIA_API_KEY` | NVIDIA Riva service |
| `openai` | OpenAI | `OPENAI_API_KEY` | Whisper API |
| `sambanova` | SambaNova | `SAMBANOVA_API_KEY` | AI acceleration platform |
| `sarvam` | Sarvam AI | `SARVAM_API_KEY` | Indic language support |
| `soniox` | Soniox | `SONIOX_API_KEY` | Low-latency streaming |
| `speechmatics` | Speechmatics | `SPEECHMATICS_API_KEY`<br>`SPEECHMATICS_RT_URL` | Real-time transcription |
| `whisper` | Local Whisper | None (local model) | Runs locally, no API key needed |

**Sources:** [README.md:147-149](), [env.example:1-61]()

### Pipecat Dependency Structure

The system installs all STT providers as optional dependencies through pipecat-ai's extras syntax:

```toml
pipecat-ai[
  assemblyai, aws, azure, cartesia, deepgram, elevenlabs, 
  fal, gladia, google, gradium, groq, hathora, nvidia, 
  openai, sambanova, sarvam, soniox, speechmatics, whisper,
  silero, soundfile
]>=0.0.101
```

This modular approach means:
- Each provider's SDK is only installed if specified
- The benchmark system can support new providers as pipecat-ai adds them
- Providers can be tested individually without requiring all dependencies

**Sources:** [pyproject.toml:24]()

## Service Configuration Flow

The following diagram shows how services are configured and instantiated during benchmark execution:

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFile[".env file<br/>API keys and credentials"]
        EnvExample["env.example<br/>Template with all variables"]
    end
    
    subgraph "Configuration Loading"
        GetConfig["get_config()<br/>stt_benchmark/config.py"]
        EnvVars["Environment Variables<br/>Loaded at runtime"]
    end
    
    subgraph "Service Instantiation"
        ServiceFactory["Service Factory<br/>create_stt_service()"]
        ServiceMap["Service Name → Class Mapping<br/>assemblyai → AssemblyAISTTService<br/>deepgram → DeepgramSTTService<br/>openai → OpenAISTTService<br/>etc."]
    end
    
    subgraph "Pipecat STT Services"
        PipecatServices["pipecat.services.* modules<br/>Each service implements STTService base"]
        AssemblyAI["AssemblyAISTTService"]
        Deepgram["DeepgramSTTService"]
        OpenAI["OpenAISTTService"]
        Azure["AzureSTTService"]
        Others["... 16+ other services"]
    end
    
    subgraph "Benchmark Execution"
        BenchmarkRunner["BenchmarkRunner<br/>Executes STT with TTFS measurement"]
        PipelineTask["PipelineTask<br/>Pipecat pipeline with observers"]
    end
    
    EnvExample -.->|"Template for"| EnvFile
    EnvFile -->|"Loaded by"| GetConfig
    GetConfig -->|"Provides credentials"| EnvVars
    
    EnvVars -->|"Service-specific keys"| ServiceFactory
    ServiceFactory -->|"Uses mapping"| ServiceMap
    ServiceMap -->|"Instantiates"| PipecatServices
    
    PipecatServices --> AssemblyAI
    PipecatServices --> Deepgram
    PipecatServices --> OpenAI
    PipecatServices --> Azure
    PipecatServices --> Others
    
    AssemblyAI -->|"Configured instance"| BenchmarkRunner
    Deepgram -->|"Configured instance"| BenchmarkRunner
    OpenAI -->|"Configured instance"| BenchmarkRunner
    
    BenchmarkRunner -->|"Runs in"| PipelineTask
```

**Key Configuration Details:**

1. **Environment Loading**: The `get_config()` function loads credentials from `.env` at runtime
2. **Service Factory Pattern**: Service names (e.g., `"deepgram"`) are mapped to pipecat-ai service classes
3. **Dynamic Instantiation**: Services are created only when needed for benchmarking
4. **Credential Injection**: Each service receives only its required credentials from the environment

**Sources:** [env.example:1-67](), [pyproject.toml:24]()

## Configuration Setup

### Step 1: Copy Environment Template

```bash
cp env.example .env
```

### Step 2: Configure Required Services

Edit `.env` and add API keys for the services you want to benchmark. You don't need to configure all services—only the ones you plan to test.

**Minimum Configuration for Quick Start:**
```bash
# One STT service (e.g., Deepgram)
DEEPGRAM_API_KEY=your_deepgram_key

# Ground truth generation
GOOGLE_API_KEY=your_gemini_key

# Semantic WER evaluation
ANTHROPIC_API_KEY=your_claude_key
```

### Step 3: Verify Configuration

Test that your service is configured correctly:

```bash
# Test a single service
uv run stt-benchmark run --services deepgram --limit 5 --test

# Test multiple services
uv run stt-benchmark run --services deepgram,openai,assemblyai --limit 5 --test
```

The `--test` flag uses a separate test database (`test_results.db`) to avoid affecting production benchmarks during configuration testing.

**Sources:** [README.md:88-94]()

## Service-Specific Notes

### Google Cloud (google)

**Special Configuration:**
- Requires a service account JSON file (not just an API key)
- Set `GOOGLE_APPLICATION_CREDENTIALS` to the path of the JSON file
- Set `GOOGLE_LOCATION` to your preferred region (e.g., `us-central1`)

**Note:** This is separate from `GOOGLE_API_KEY`, which is used for Gemini ground truth generation.

### AWS (aws)

**Required Credentials:**
- AWS Access Key ID and Secret Access Key
- Region specification (e.g., `us-east-1`)

**IAM Permissions Needed:**
- `transcribe:StartStreamTranscription`
- `transcribe:SendAudioEvent`

### Deepgram Variants

The system supports two Deepgram configurations:
- `deepgram`: Uses the default Nova-2 model
- `deepgram_flux`: Uses the Flux model variant

Both use the same `DEEPGRAM_API_KEY` but represent different model endpoints.

### Whisper (Local)

The `whisper` service runs locally and requires no API key. It uses the OpenAI Whisper model loaded into memory. Performance depends on your hardware (GPU recommended for reasonable latency).

**Sources:** [env.example:29-31](), [env.example:5-7](), [env.example:16-17]()

## Running Benchmarks with Specific Services

### Single Service

```bash
uv run stt-benchmark run --services deepgram
```

### Multiple Services

```bash
uv run stt-benchmark run --services deepgram,openai,assemblyai
```

### All Configured Services

```bash
uv run stt-benchmark run --services all
```

The `--services all` option benchmarks every service for which credentials are configured in `.env`. Services without credentials are automatically skipped.

**Sources:** [README.md:155-164]()

## Service Integration Architecture

The following diagram shows how the benchmark system integrates with STT service APIs through the pipecat-ai abstraction layer:

```mermaid
graph TB
    subgraph "STT Benchmark CLI"
        RunCommand["run command<br/>--services deepgram,openai"]
        ServiceList["Requested Services<br/>List of service names"]
    end
    
    subgraph "Service Factory Layer"
        CreateService["create_stt_service(name, config)<br/>Factory function"]
        ServiceRegistry["Service Registry<br/>name → pipecat class mapping"]
    end
    
    subgraph "Pipecat STT Abstraction"
        STTServiceBase["STTService<br/>Base class with standard interface"]
        
        subgraph "Concrete Implementations"
            DeepgramService["DeepgramSTTService<br/>from pipecat.services.deepgram"]
            OpenAIService["OpenAISTTService<br/>from pipecat.services.openai"]
            AssemblyAIService["AssemblyAISTTService<br/>from pipecat.services.assemblyai"]
        end
    end
    
    subgraph "External STT APIs"
        DeepgramAPI["Deepgram API<br/>wss://api.deepgram.com"]
        OpenAIAPI["OpenAI API<br/>https://api.openai.com"]
        AssemblyAIAPI["AssemblyAI API<br/>wss://api.assemblyai.com"]
    end
    
    subgraph "Benchmark Measurement"
        PipelineTask["PipelineTask<br/>Runs STT service in pipeline"]
        Observers["Observers:<br/>• MetricsCollector (TTFS)<br/>• TranscriptionCollector (text)"]
        Database["results.db<br/>benchmark_results table"]
    end
    
    RunCommand -->|"Parse service names"| ServiceList
    ServiceList -->|"For each service"| CreateService
    CreateService -->|"Lookup class"| ServiceRegistry
    
    ServiceRegistry -->|"Instantiate"| DeepgramService
    ServiceRegistry -->|"Instantiate"| OpenAIService
    ServiceRegistry -->|"Instantiate"| AssemblyAIService
    
    DeepgramService -->|"Inherits from"| STTServiceBase
    OpenAIService -->|"Inherits from"| STTServiceBase
    AssemblyAIService -->|"Inherits from"| STTServiceBase
    
    DeepgramService -->|"WebSocket connection"| DeepgramAPI
    OpenAIService -->|"HTTPS streaming"| OpenAIAPI
    AssemblyAIService -->|"WebSocket connection"| AssemblyAIAPI
    
    STTServiceBase -->|"Used in"| PipelineTask
    PipelineTask -->|"Emits frames to"| Observers
    Observers -->|"Store metrics"| Database
```

**Key Architecture Points:**

1. **Service Name Resolution**: The CLI accepts human-readable service names (e.g., `"deepgram"`) which are mapped to pipecat-ai service classes
2. **Standard Interface**: All services implement the `STTService` base class, providing a consistent API for the benchmark system
3. **Transport Abstraction**: Services handle their own API protocol (WebSocket, HTTPS streaming, etc.) internally
4. **Observer Pattern**: The benchmark system doesn't need to know service-specific details—it just observes the standard frames emitted by pipecat

**Sources:** [README.md:155-164](), [pyproject.toml:24]()

## Provider Verification

The `export` command enables STT service providers to verify benchmark results for their specific service. This is useful for providers who want to reproduce the measurements or investigate specific performance characteristics.

### Export Package Contents

When you run the export command for a service, it creates a timestamped directory containing:

```
stt_benchmark_data/exports/<service_name>_<timestamp>/
├── README.md                    # Service-specific analysis and metrics
├── results.csv                  # Detailed per-sample results
├── summary.json                 # Aggregate statistics
└── samples/                     # Audio files that were benchmarked
    ├── sample_001.wav
    ├── sample_002.wav
    └── ...
```

### Exporting Results

```bash
# Export results for a specific service
uv run stt-benchmark export --service deepgram

# Export with custom output directory
uv run stt-benchmark export --service deepgram --output-dir ./provider_verification
```

### Export Data Schema

The `results.csv` file contains the following columns:

| Column | Description |
|--------|-------------|
| `sample_id` | Unique identifier for the audio sample |
| `file_path` | Path to the audio file in the export package |
| `duration` | Audio duration in seconds |
| `ttfb_seconds` | Time to final segment (TTFS) for this sample |
| `transcription` | STT service output text |
| `ground_truth` | Reference transcription (if available) |
| `wer` | Semantic WER for this sample (if calculated) |
| `error` | Any error message if transcription failed |

The `summary.json` file contains aggregate statistics:

```json
{
  "service_name": "deepgram",
  "total_samples": 1000,
  "successful_transcriptions": 998,
  "success_rate": 0.998,
  "ttfs_metrics": {
    "median": 0.247,
    "p95": 0.298,
    "p99": 0.326,
    "mean": 0.256
  },
  "wer_metrics": {
    "pooled_wer": 0.0162,
    "mean_wer": 0.0171,
    "perfect_transcriptions": 765
  }
}
```

### Provider Verification Workflow

```mermaid
graph LR
    subgraph "Provider Receives Export"
        ExportPkg["Export Package<br/>Audio + CSV + README"]
    end
    
    subgraph "Provider Verification"
        LoadSamples["Load audio samples<br/>from samples/ directory"]
        RunOwnBenchmark["Run own benchmarking tool<br/>using same audio files"]
        CompareResults["Compare TTFS/accuracy<br/>against provided CSV"]
    end
    
    subgraph "Analysis"
        IdentifyDifferences["Identify discrepancies<br/>• Configuration differences?<br/>• Model version changes?<br/>• Regional routing?"]
        Feedback["Provide feedback<br/>to benchmark maintainers"]
    end
    
    ExportPkg -->|"Contains"| LoadSamples
    LoadSamples --> RunOwnBenchmark
    RunOwnBenchmark --> CompareResults
    CompareResults --> IdentifyDifferences
    IdentifyDifferences --> Feedback
```

**Use Cases for Provider Verification:**

1. **Reproduce Results**: Verify that the benchmark accurately represents your service's performance
2. **Investigate Outliers**: Deep-dive into specific samples with high latency or poor accuracy
3. **Configuration Validation**: Confirm that the benchmark used appropriate API parameters for your service
4. **Model Version Tracking**: Verify which model version was used (important for services with multiple models)

**Sources:** [README.md:200-221]()

## Adding or Testing New Services

### Prerequisites

1. The service must be supported by pipecat-ai (or you must add support to pipecat-ai first)
2. You must have API credentials for the service

### Adding a New Service to the Benchmark

If pipecat-ai already supports a service that isn't yet in the benchmark:

1. **Add the service to pipecat-ai dependencies** in `pyproject.toml`:
   ```toml
   pipecat-ai[...,new_service,...]
   ```

2. **Add environment variables** to `env.example`:
   ```bash
   # New Service
   NEW_SERVICE_API_KEY=
   ```

3. **Update the service registry** (if the service name mapping isn't automatic)

4. **Test the integration**:
   ```bash
   uv run stt-benchmark run --services new_service --limit 5 --test
   ```

### Testing Service Configuration Changes

Use the test database to experiment with different service configurations:

```bash
# Test with different VAD settings
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.3 --limit 10 --test

# Test with limited samples to verify connectivity
uv run stt-benchmark run --services new_service --limit 5 --test

# Review test results without affecting production data
uv run stt-benchmark report --test
```

The `--test` flag ensures all data is written to `test_results.db` instead of `results.db`, allowing safe experimentation.

**Sources:** [pyproject.toml:24](), [env.example:1-67]()

## Service Performance Comparison

For a complete comparison of service performance metrics (TTFS latency, accuracy, success rates), see the [Results Summary](#1.1) and [report command](#3.5).

To understand how to interpret service performance in the context of production voice agents, see [Interpreting TTFS Metrics](#4.2) and [WER Quality Tiers](#5.3).

**Sources:** [README.md:5-50]()

---

# Page: Service List & Configuration

# Service List & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive reference for all STT (Speech-to-Text) services supported by the benchmark framework, along with their configuration requirements. Each service requires specific API keys and environment variables to function properly.

For information about using the `export` command to verify benchmark results with providers, see [Provider Verification](#9.2). For details on service-specific performance results, see [Key Results & Pareto Frontier](#1.1).

---

## Complete Service Reference

The framework currently supports **20+ STT services** through the pipecat-ai abstraction layer, plus two additional LLM services for evaluation:

| Service Name | Provider | Required Environment Variables | Pipecat Extra |
|--------------|----------|--------------------------------|---------------|
| `assemblyai` | AssemblyAI | `ASSEMBLYAI_API_KEY` | `assemblyai` |
| `aws` | AWS Transcribe | `AWS_SECRET_ACCESS_KEY`<br/>`AWS_ACCESS_KEY_ID`<br/>`AWS_REGION` | `aws` |
| `azure` | Azure Speech | `AZURE_SPEECH_API_KEY`<br/>`AZURE_SPEECH_REGION` | `azure` |
| `cartesia` | Cartesia | `CARTESIA_API_KEY` | `cartesia` |
| `deepgram` | Deepgram | `DEEPGRAM_API_KEY` | `deepgram` |
| `deepgram_flux` | Deepgram Flux | `DEEPGRAM_API_KEY` | `deepgram` |
| `elevenlabs` | ElevenLabs | `ELEVENLABS_API_KEY` | `elevenlabs` |
| `fal` | Fal.ai | `FAL_KEY` | `fal` |
| `gladia` | Gladia | `GLADIA_API_KEY`<br/>`GLADIA_REGION` | `gladia` |
| `google` | Google Cloud Speech | `GOOGLE_APPLICATION_CREDENTIALS`<br/>`GOOGLE_LOCATION` | `google` |
| `gradium` | Gradium | `GRADIUM_API_KEY`<br/>`GRADIUM_BASE_URL` | `gradium` |
| `groq` | Groq | `GROQ_API_KEY` | `groq` |
| `hathora` | Hathora | `HATHORA_API_KEY` | `hathora` |
| `nvidia` | NVIDIA | `NVIDIA_API_KEY` | `nvidia` |
| `openai` | OpenAI Whisper API | `OPENAI_API_KEY` | `openai` |
| `sambanova` | SambaNova | `SAMBANOVA_API_KEY` | `sambanova` |
| `sarvam` | Sarvam | `SARVAM_API_KEY` | `sarvam` |
| `soniox` | Soniox | `SONIOX_API_KEY` | `soniox` |
| `speechmatics` | Speechmatics | `SPEECHMATICS_API_KEY`<br/>`SPEECHMATICS_RT_URL` | `speechmatics` |
| `whisper` | Local Whisper | *(no API key required)* | `whisper` |

### Additional LLM Services

| Service | Purpose | Required Environment Variables | Library |
|---------|---------|--------------------------------|---------|
| **Gemini** | Ground truth generation | `GOOGLE_API_KEY` | `google-genai` |
| **Claude** | Semantic WER evaluation | `ANTHROPIC_API_KEY` | `anthropic` |

**Sources:** [env.example:1-67](), [README.md:147-149](), [pyproject.toml:24]()

---

## Configuration System Architecture

The following diagram illustrates how environment variables flow through the configuration system to instantiate STT services:

```mermaid
graph TB
    subgraph "Configuration Source"
        EnvFile[".env file<br/>(user-created)"]
        EnvExample["env.example<br/>(template)"]
    end
    
    subgraph "Environment Loading"
        DotEnv["python-dotenv<br/>automatic loading"]
        OsEnviron["os.environ"]
    end
    
    subgraph "Configuration Objects"
        ConfigModule["get_config()<br/>pydantic-settings"]
        ConfigObj["Config object<br/>typed settings"]
    end
    
    subgraph "Service Instantiation"
        RunCmd["stt-benchmark run<br/>--services flag"]
        ServiceFactory["Service factory<br/>create_stt_service()"]
        PipecatServices["Pipecat STT Services<br/>(20+ providers)"]
    end
    
    subgraph "Ground Truth & WER"
        GTCmd["stt-benchmark ground-truth"]
        WERCmd["stt-benchmark wer"]
        GeminiClient["google.genai.Client<br/>GOOGLE_API_KEY"]
        ClaudeClient["anthropic.Client<br/>ANTHROPIC_API_KEY"]
    end
    
    EnvExample -.->|"copy template"| EnvFile
    EnvFile -->|"loads at startup"| DotEnv
    DotEnv --> OsEnviron
    OsEnviron --> ConfigModule
    ConfigModule --> ConfigObj
    
    RunCmd --> ServiceFactory
    ConfigObj -->|"API credentials"| ServiceFactory
    ServiceFactory --> PipecatServices
    
    GTCmd --> GeminiClient
    WERCmd --> ClaudeClient
    ConfigObj -->|"GOOGLE_API_KEY"| GeminiClient
    ConfigObj -->|"ANTHROPIC_API_KEY"| ClaudeClient
```

**Service Name Resolution**

```mermaid
graph LR
    subgraph "CLI Input"
        UserInput["--services deepgram,openai,all"]
    end
    
    subgraph "Service Name Processing"
        ParseServices["parse service names<br/>split by comma"]
        AllExpansion["'all' expands to<br/>all configured services"]
        ValidateKeys["validate API keys exist<br/>in environment"]
    end
    
    subgraph "Pipecat Provider Mapping"
        ServiceMap["service_name → provider_class"]
        DeepgramMap["'deepgram' → DeepgramSTTService"]
        OpenAIMap["'openai' → OpenAISTTService"]
        AzureMap["'azure' → AzureSTTService"]
        OtherMaps["... 17+ other mappings"]
    end
    
    subgraph "Service Construction"
        CreateService["create_stt_service(name, config)"]
        ServiceInstance["Pipecat STT Service instance<br/>ready for benchmarking"]
    end
    
    UserInput --> ParseServices
    ParseServices --> AllExpansion
    AllExpansion --> ValidateKeys
    
    ValidateKeys --> ServiceMap
    ServiceMap --> DeepgramMap
    ServiceMap --> OpenAIMap
    ServiceMap --> AzureMap
    ServiceMap --> OtherMaps
    
    DeepgramMap --> CreateService
    OpenAIMap --> CreateService
    AzureMap --> CreateService
    OtherMaps --> CreateService
    
    CreateService --> ServiceInstance
```

**Sources:** [env.example:1-67](), [pyproject.toml:22-48]()

---

## Environment Variable Configuration

### Setup Process

1. **Copy the template file:**
   ```bash
   cp env.example .env
   ```

2. **Edit `.env` with your API keys:**
   The `.env` file is automatically loaded at runtime. Never commit this file to version control (it is in `.gitignore`).

3. **Verify configuration:**
   ```bash
   # List which services have valid credentials
   uv run stt-benchmark run --services all --dry-run
   ```

**Sources:** [README.md:89-94](), [env.example:1-67]()

---

## Service-Specific Configuration Details

### Multi-Variable Services

Some services require multiple environment variables for full configuration:

#### AWS Transcribe
```bash
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_ACCESS_KEY_ID=your_access_key
AWS_REGION=us-east-1  # or your preferred region
```

#### Azure Speech
```bash
AZURE_SPEECH_API_KEY=your_api_key
AZURE_SPEECH_REGION=eastus  # or your deployed region
```

#### Google Cloud Speech
```bash
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
GOOGLE_LOCATION=us-central1  # or your preferred location
```
**Note:** This requires a service account JSON file with Speech-to-Text API permissions.

#### Gladia
```bash
GLADIA_API_KEY=your_api_key
GLADIA_REGION=us  # or eu
```

#### Gradium
```bash
GRADIUM_API_KEY=your_api_key
GRADIUM_BASE_URL=https://your-instance.gradium.com
```

#### Speechmatics
```bash
SPEECHMATICS_API_KEY=your_api_key
SPEECHMATICS_RT_URL=wss://rt.speechmatics.com  # real-time websocket URL
```

**Sources:** [env.example:4-61]()

---

## Special Service Configurations

### Deepgram Variants

The framework supports two Deepgram service variants:

| Service Name | Model | Configuration |
|--------------|-------|---------------|
| `deepgram` | Nova-2 (standard) | Uses `DEEPGRAM_API_KEY` |
| `deepgram_flux` | Flux (specialized model) | Uses same `DEEPGRAM_API_KEY` |

Both variants use the same API key but represent different Deepgram models for comparison purposes.

### Local Whisper

The `whisper` service runs OpenAI's Whisper model locally and does not require an API key. It does require:

- Sufficient disk space for model files
- CPU/GPU resources for inference
- The `whisper` pipecat extra (included in dependencies)

**Sources:** [README.md:147](), [pyproject.toml:24]()

---

## LLM Services Configuration

### Gemini (Ground Truth Generation)

**Service:** `ground-truth` command  
**Model:** `gemini-2.0-flash-exp`  
**Required Variable:** `GOOGLE_API_KEY`

```bash
# Different from Google Cloud Speech credentials
GOOGLE_API_KEY=your_gemini_api_key
```

This is distinct from `GOOGLE_APPLICATION_CREDENTIALS` used for Google Cloud Speech. The Gemini service uses the `google-genai` library for transcription generation.

### Claude (Semantic WER Evaluation)

**Service:** `wer` command  
**Model:** `claude-3-5-sonnet`  
**Required Variable:** `ANTHROPIC_API_KEY`

```bash
ANTHROPIC_API_KEY=your_claude_api_key
```

Claude performs semantic comparison between ground truth and STT transcriptions, generating WER metrics and reasoning traces.

**Sources:** [env.example:62-66](), [pyproject.toml:42-44](), [README.md:68-72]()

---

## Dependency Installation

All service providers are installed via the pipecat-ai package with optional extras. The complete dependency specification:

```toml
pipecat-ai[
    assemblyai,aws,azure,cartesia,deepgram,elevenlabs,
    fal,gladia,google,gradium,groq,hathora,nvidia,
    openai,sambanova,sarvam,soniox,speechmatics,whisper,
    silero,soundfile
]>=0.0.101
```

### Installing Specific Services Only

If you only need certain services, you can modify the dependency:

```bash
# Example: Only install Deepgram and OpenAI support
uv add "pipecat-ai[deepgram,openai,silero,soundfile]>=0.0.101"
```

**Note:** `silero` (VAD) and `soundfile` (audio processing) are required for all benchmarking operations.

**Sources:** [pyproject.toml:24]()

---

## Configuration Validation

The framework validates API keys at runtime when services are instantiated. Missing credentials will result in clear error messages:

```
Error: Service 'deepgram' requires environment variable: DEEPGRAM_API_KEY
```

### Testing Configuration

Use the `--test` flag to test service configuration without affecting production data:

```bash
# Test a specific service configuration
uv run stt-benchmark run --services deepgram --test --limit 5
```

This creates a separate `test_results.db` database for isolated testing. For more information on test vs production databases, see [Test vs Production Databases](#6.3).

**Sources:** [README.md:154-164]()

---

## Running Benchmarks with Service Selection

### Single Service
```bash
uv run stt-benchmark run --services deepgram
```

### Multiple Services
```bash
uv run stt-benchmark run --services deepgram,openai,azure
```

### All Configured Services
```bash
uv run stt-benchmark run --services all
```

The `all` keyword expands to include every service that has valid API credentials in the environment.

**Sources:** [README.md:154-164]()

---

# Page: Provider Verification

# Provider Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cli.md](docs/cli.md)
- [src/stt_benchmark/cli/export.py](src/stt_benchmark/cli/export.py)

</details>



## Purpose and Scope

This page documents the provider verification system, which enables STT service providers to independently verify the benchmark results published for their service. The system exports all necessary data—ground truth transcriptions, service outputs, WER metrics, and sample metadata—in a transparent, auditable format.

For information about how WER metrics are calculated, see [Semantic WER Evaluation](#5). For information about viewing benchmark results, see [Understanding Reports](#7.1).

---

## Overview

The provider verification system addresses a key challenge in benchmarking: how can providers trust published results when they can't see the underlying data? The solution is to export all benchmark data for a specific service in a structured format that allows providers to:

1. **Verify transcriptions** - Compare exported transcriptions against their service logs to confirm accuracy
2. **Verify ground truth** - Listen to audio samples and assess whether reference transcriptions are reasonable
3. **Recalculate WER** - Apply their own WER methodology to the normalized text pairs
4. **Identify disputes** - Reference specific `sample_id` values when discussing questionable results

The export system maintains fairness by only exporting data for the requested service—no competitor data is included. All exports reference the public HuggingFace dataset, enabling providers to access the original audio files.

**Sources:** [README.md:52-54](), [docs/cli.md:427-500](), [src/stt_benchmark/cli/export.py:1-283]()

---

## Export Command

The `export` command generates a complete verification package for a specific service:

```bash
# Export all data for a service
uv run stt-benchmark export -s deepgram

# Export to custom directory
uv run stt-benchmark export -s deepgram -o ./deepgram_verification

# Export specific format
uv run stt-benchmark export -s deepgram --format csv

# Export for specific model
uv run stt-benchmark export -s deepgram --model nova-3

# Export from test database
uv run stt-benchmark export -s deepgram --test
```

### Command Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-s, --service` | TEXT | (required) | Service name to export data for |
| `-o, --output` | TEXT | `./export_{service}` | Output directory for generated files |
| `-m, --model` | TEXT | - | Filter by specific model name |
| `-f, --format` | TEXT | `all` | Export format: `csv`, `json`, or `all` |
| `-t, --test` | BOOL | `False` | Export from test database instead of main database |

The command accepts any service name from the supported services list (see [Service List & Configuration](#9.1)). The `--test` flag enables exporting results from experimental benchmarks without affecting production data.

**Sources:** [docs/cli.md:427-461](), [src/stt_benchmark/cli/export.py:29-92]()

---

## Export Package Structure

When using `--format all` (default), the export creates a self-contained verification package:

```
export_deepgram/
├── deepgram_results.csv       # Tabular data (spreadsheet-friendly)
├── deepgram_results.json      # Structured data with metadata
└── README.md                  # Verification instructions
```

### CSV Format

The CSV file contains all results in a flat tabular format suitable for Excel, Google Sheets, or data analysis tools. Each row represents one audio sample with all associated metrics.

### JSON Format

The JSON file includes metadata and structured results:

```json
{
  "metadata": {
    "service": "deepgram",
    "model": "nova-3",
    "sample_count": 1000,
    "dataset": "pipecat-ai/smart-turn-data-v3.1-train",
    "notes": "WER is semantic WER - only errors that affect LLM understanding"
  },
  "results": [
    {
      "sample_id": "f3464b75",
      "dataset_index": 42,
      "audio_duration_seconds": 3.2,
      "ground_truth": "Resume playing",
      "transcription": "resume playing",
      "normalized_reference": "resume playing",
      "normalized_hypothesis": "resume playing",
      "wer": 0.0,
      "substitutions": 0,
      "deletions": 0,
      "insertions": 0,
      "reference_words": 2,
      "ttfb_seconds": 0.247
    }
  ]
}
```

### README.md

The README provides verification instructions, methodology documentation, and guidance on accessing the original audio files from HuggingFace.

**Sources:** [docs/cli.md:462-500](), [src/stt_benchmark/cli/export.py:144-166]()

---

## Data Fields Reference

Each exported record contains the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `sample_id` | STRING | Unique identifier for the audio sample (used in database and reports) |
| `dataset_index` | INT | Index in the source HuggingFace dataset for retrieving audio |
| `audio_duration_seconds` | FLOAT | Duration of the audio sample |
| `ground_truth` | STRING | Reference transcription (Gemini-generated + human-reviewed) |
| `transcription` | STRING | Transcription returned by the STT service |
| `normalized_reference` | STRING | Normalized ground truth used for WER calculation |
| `normalized_hypothesis` | STRING | Normalized transcription used for WER calculation |
| `wer` | FLOAT | Semantic Word Error Rate (0.0 = perfect, 1.0 = 100% error) |
| `substitutions` | INT | Count of word substitutions (semantically meaningful) |
| `deletions` | INT | Count of deleted words (semantically meaningful) |
| `insertions` | INT | Count of inserted words (semantically meaningful) |
| `reference_words` | INT | Total words in normalized reference (denominator for WER) |
| `ttfb_seconds` | FLOAT | Time To First Byte latency measurement |

### Normalization Process

The `normalized_reference` and `normalized_hypothesis` fields show the text that was compared when calculating WER. Normalization removes superficial differences:

- Lowercased
- Punctuation removed
- Extra whitespace collapsed
- Contractions expanded ("don't" → "do not")

Semantic WER evaluation (by Claude) then determines which remaining differences actually matter. See [What Semantic WER Measures](#5.1) for the complete evaluation criteria.

**Sources:** [docs/cli.md:473-489](), [src/stt_benchmark/cli/export.py:118-136]()

---

## Verification Workflow

### Diagram: Provider Verification Process

```mermaid
graph TB
    subgraph "Benchmark System"
        ExportCmd["export_service_data()<br/>CLI command"]
        GetData["db.get_report_data()<br/>Query all service results"]
        BuildRecords["Build export records<br/>Join with sample metadata"]
        WriteCSV["_export_csv()<br/>Write CSV file"]
        WriteJSON["_export_json()<br/>Write JSON file"]
        WriteREADME["_export_readme()<br/>Write instructions"]
    end
    
    subgraph "Export Package"
        CSV["service_results.csv"]
        JSON["service_results.json"]
        README["README.md"]
    end
    
    subgraph "Provider Verification"
        Step1["1. Compare transcriptions<br/>vs service logs"]
        Step2["2. Verify ground truth<br/>listen to audio samples"]
        Step3["3. Recalculate WER<br/>using own methodology"]
        Step4["4. Identify disputes<br/>note sample_id values"]
    end
    
    subgraph "Data Sources"
        DB[("Database<br/>results.db or test_results.db")]
        HF["HuggingFace Dataset<br/>pipecat-ai/smart-turn-data-v3.1-train"]
    end
    
    ExportCmd --> GetData
    GetData --> DB
    GetData --> BuildRecords
    BuildRecords --> WriteCSV
    BuildRecords --> WriteJSON
    BuildRecords --> WriteREADME
    
    WriteCSV --> CSV
    WriteJSON --> JSON
    WriteREADME --> README
    
    CSV --> Step1
    JSON --> Step1
    README --> Step1
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    
    HF -.->|"Access audio via<br/>dataset_index"| Step2
```

**Sources:** [src/stt_benchmark/cli/export.py:94-166]()

### Step-by-Step Verification Process

**1. Run Export Command**

```bash
uv run stt-benchmark export -s your-service -o ./verification
```

The system queries the database for all results associated with the specified service and generates the verification package.

**2. Compare Transcriptions Against Service Logs**

Use the `transcription` field to verify these match your service's actual outputs. Look for:
- Exact text matches
- Timestamp alignment (via `sample_id` and `dataset_index`)
- Any systematic differences that might indicate configuration issues

**3. Verify Ground Truth Quality**

Access the audio files from HuggingFace:

```python
from datasets import load_dataset
ds = load_dataset("pipecat-ai/smart-turn-data-v3.1-train")
# Use dataset_index to find specific samples
audio = ds[dataset_index]['audio']
```

Listen to samples and assess whether the `ground_truth` transcriptions are accurate. Ground truth is generated by Gemini and human-reviewed, but errors may still occur.

**4. Recalculate WER**

The export provides both raw and normalized text:
- Use `normalized_reference` and `normalized_hypothesis` for consistent comparison
- Apply your own WER calculation methodology
- Compare your results to the `wer` field in the export

**5. Document Disputes**

For any samples where you believe the benchmark result is incorrect, note:
- The `sample_id` (unique identifier)
- Your calculated WER vs. exported WER
- The specific issue (ground truth error, transcription mismatch, etc.)

**Sources:** [docs/cli.md:490-500](), [src/stt_benchmark/cli/export.py:160-166]()

---

## Implementation Architecture

### Diagram: Export System Data Flow

```mermaid
graph TB
    subgraph "CLI Entry Point"
        CLI["export.py::export_service_data()<br/>Parse arguments, setup"]
    end
    
    subgraph "Database Layer"
        DB[("Database instance<br/>db_path = config.data_dir / results.db")]
        GetReport["db.get_report_data()<br/>(service_name, model_name)"]
        GetSamples["db.get_all_samples()"]
        
        Tables[("benchmark_results<br/>ground_truths<br/>wer_metrics<br/>samples")]
    end
    
    subgraph "Data Processing"
        Join["Join report_data<br/>with sample metadata"]
        BuildRecord["Build export record<br/>with all fields"]
    end
    
    subgraph "Export Writers"
        CSVWriter["_export_csv()<br/>csv.DictWriter"]
        JSONWriter["_export_json()<br/>json.dump with metadata"]
        READMEWriter["_export_readme()<br/>template with service info"]
    end
    
    subgraph "Output Files"
        OutDir["output_dir/<br/>export_{service}/"]
        CSVFile["service_results.csv"]
        JSONFile["service_results.json"]
        READMEFile["README.md"]
    end
    
    CLI --> DB
    DB --> GetReport
    DB --> GetSamples
    GetReport --> Tables
    GetSamples --> Tables
    
    GetReport --> Join
    GetSamples --> Join
    Join --> BuildRecord
    
    BuildRecord --> CSVWriter
    BuildRecord --> JSONWriter
    BuildRecord --> READMEWriter
    
    CSVWriter --> OutDir
    JSONWriter --> OutDir
    READMEWriter --> OutDir
    
    OutDir --> CSVFile
    OutDir --> JSONFile
    OutDir --> READMEFile
```

**Sources:** [src/stt_benchmark/cli/export.py:94-166]()

### Code Structure

The export system is implemented in [src/stt_benchmark/cli/export.py]():

**Main Entry Point**

[src/stt_benchmark/cli/export.py:29-92]() - `export_service_data()` function handles argument parsing and delegates to async implementation. Key steps:
1. Parse service name using `parse_service(service)` [src/stt_benchmark/cli/export.py:20-26]()
2. Determine output directory (default: `./export_{service}`)
3. Determine database path (main or test) based on `--test` flag
4. Call async `_export_data()` function

**Data Retrieval**

[src/stt_benchmark/cli/export.py:94-166]() - `_export_data()` function queries the database and builds export records:
1. Initialize database with optional custom path: `Database(db_path=db_path)`
2. Query service results: `await db.get_report_data(service_name, model_name)` [src/stt_benchmark/cli/export.py:106]()
3. Query sample metadata: `await db.get_all_samples()` [src/stt_benchmark/cli/export.py:114]()
4. Build unified records by joining data [src/stt_benchmark/cli/export.py:118-136]()

The `get_report_data()` method returns dictionaries containing:
- Sample identifiers and duration
- Ground truth and service transcription
- Normalized reference and hypothesis texts
- WER metrics (wer, substitutions, deletions, insertions, reference_words)
- Latency metrics (ttfb)

**Export Writers**

Three specialized writer functions handle different output formats:

1. **CSV Writer** [src/stt_benchmark/cli/export.py:168-177]() - Uses `csv.DictWriter` to create tabular output
2. **JSON Writer** [src/stt_benchmark/cli/export.py:180-199]() - Wraps records with metadata (service name, model, sample count, dataset source)
3. **README Writer** [src/stt_benchmark/cli/export.py:202-282]() - Generates markdown documentation with field descriptions, verification steps, and access instructions

**Database Isolation**

The export command respects database isolation via the `--test` flag:
- Without `--test`: Reads from `stt_benchmark_data/results.db`
- With `--test`: Reads from `stt_benchmark_data/test_results.db`

This allows providers to export experimental benchmark results without exposing production data.

**Sources:** [src/stt_benchmark/cli/export.py:1-283]()

---

## Security and Privacy Considerations

### Data Isolation

The export system only includes data for the requested service. The implementation ensures:
- No competitor transcriptions are included in the export
- No cross-service data leakage
- Only samples where the specific service has results are exported

This is enforced at the database query level: `get_report_data(service_name, model_name)` filters results by service name before any data processing occurs.

### Public Dataset References

All audio samples are from the public HuggingFace dataset `pipecat-ai/smart-turn-data-v3.1-train`. The export includes `dataset_index` fields that allow providers to:
- Access original audio files via HuggingFace
- Verify sample selection is unbiased
- Reproduce benchmark conditions

### Ground Truth Transparency

The export includes both the `ground_truth` (reference transcription) and `normalized_reference` (text used in WER calculation). This transparency allows providers to:
- Assess ground truth quality
- Understand how normalization affects results
- Challenge questionable reference transcriptions

**Sources:** [src/stt_benchmark/cli/export.py:106-137](), [docs/cli.md:490-500]()

---

## Use Cases

### Provider Review of Published Results

When benchmark results are published (e.g., in the README), providers can:

```bash
# Export their service's data
uv run stt-benchmark export -s their-service

# Review the package
cd export_their-service
# Open CSV in spreadsheet software or analyze JSON programmatically
```

### Dispute Resolution

If a provider believes their WER is calculated incorrectly:

1. Export their data
2. Identify problematic samples by `sample_id`
3. Provide specific examples when contacting benchmark maintainers
4. Reference `dataset_index` for unambiguous sample identification

### Third-Party Verification

Independent researchers can:
- Access exported data from providers
- Verify WER calculations using alternative methodologies
- Audit ground truth quality
- Reproduce results using the same audio samples

### Model-Specific Analysis

Providers testing multiple models can compare exports:

```bash
# Export for different models
uv run stt-benchmark export -s their-service --model model-v1 -o v1_export
uv run stt-benchmark export -s their-service --model model-v2 -o v2_export

# Compare results between models
```

**Sources:** [docs/cli.md:490-500](), [README.md:52-54]()

---

# Page: Advanced Topics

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

# Page: Creating Custom Datasets

# Creating Custom Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [scripts/create_hf_dataset.py](scripts/create_hf_dataset.py)

</details>



This document explains how to create custom HuggingFace datasets for the STT Benchmark system. While the default workflow uses the People's Speech dataset, you can package your own audio samples and ground truth transcriptions into a compatible dataset format.

**Scope:** This page covers the `create_hf_dataset.py` script and the process of packaging custom audio data. For information about downloading the default dataset, see [Download Command](#3.1). For information about generating ground truth transcriptions, see [Ground Truth Management](#3.3).

---

## Overview

The benchmark system expects audio samples in a specific format that can be loaded from HuggingFace datasets. Custom datasets allow you to:

- Benchmark STT services on domain-specific audio (medical, legal, technical, etc.)
- Test performance on specific accents, languages, or audio conditions
- Create proprietary internal benchmarks
- Reproduce and share benchmark configurations

**Custom Dataset Creation Workflow**

```mermaid
graph TB
    subgraph "Input: Your Data"
        RawAudio["Raw Audio Files<br/>(any format: mp3, wav, etc.)"]
        Transcripts["Ground Truth<br/>Transcriptions"]
    end
    
    subgraph "Preparation"
        Convert["Convert to 16kHz PCM<br/>using ffmpeg/sox"]
        FormatGT["Format as JSONL<br/>with required fields"]
    end
    
    subgraph "File System Structure"
        AudioDir["stt_benchmark_data/audio/<br/>*.pcm files"]
        JSONL["ground_truth.jsonl<br/>metadata file"]
    end
    
    subgraph "Dataset Creation"
        Script["create_hf_dataset.py<br/>--ground-truth<br/>--audio-dir<br/>--output"]
    end
    
    subgraph "Output: HuggingFace Dataset"
        DatasetDir["stt_benchmark_dataset/<br/>dataset_info.json<br/>data-00000-of-00001.arrow<br/>state.json"]
        Schema["Features:<br/>• sample_id: string<br/>• audio: Audio(16kHz)<br/>• duration_seconds: float<br/>• transcription: string"]
    end
    
    subgraph "Usage"
        LocalLoad["Load locally:<br/>Dataset.load_from_disk()"]
        HFUpload["Upload to HuggingFace:<br/>dataset.push_to_hub()"]
        BenchRun["stt-benchmark download<br/>from your dataset"]
    end
    
    RawAudio --> Convert
    Convert --> AudioDir
    
    Transcripts --> FormatGT
    FormatGT --> JSONL
    
    AudioDir --> Script
    JSONL --> Script
    
    Script --> DatasetDir
    DatasetDir --> Schema
    
    DatasetDir --> LocalLoad
    DatasetDir --> HFUpload
    
    LocalLoad --> BenchRun
    HFUpload --> BenchRun
```

Sources: [scripts/create_hf_dataset.py:1-121]()

---

## Prerequisites

### Required Software

| Tool | Purpose | Installation |
|------|---------|--------------|
| Python 3.11+ | Script execution | Included with `uv` |
| `ffmpeg` or `sox` | Audio conversion to PCM | `brew install ffmpeg` or `apt install ffmpeg` |
| `datasets` library | HuggingFace dataset creation | Installed via `uv` |

### Required Data

1. **Audio files** - Your source audio in any format
2. **Ground truth transcriptions** - Accurate reference transcriptions for each audio file
3. **Sample metadata** - Duration information for each audio file

---

## Audio File Preparation

### Converting to 16kHz PCM Format

The benchmark system requires audio in **16-bit signed PCM format at 16kHz sampling rate**. This matches the format used by the People's Speech dataset and most STT services.

**Using ffmpeg:**

```bash
# Single file conversion
ffmpeg -i input.wav -ar 16000 -ac 1 -f s16le -acodec pcm_s16le output.pcm

# Batch conversion
for file in *.wav; do
    ffmpeg -i "$file" -ar 16000 -ac 1 -f s16le -acodec pcm_s16le "${file%.wav}.pcm"
done
```

**Using sox:**

```bash
# Single file conversion
sox input.mp3 -r 16000 -c 1 -e signed-integer -b 16 output.pcm

# Batch conversion
for file in *.mp3; do
    sox "$file" -r 16000 -c 1 -e signed-integer -b 16 "${file%.mp3}.pcm"
done
```

### Organizing Audio Files

Place all `.pcm` files in the `stt_benchmark_data/audio/` directory:

```
stt_benchmark_data/
└── audio/
    ├── sample_001.pcm
    ├── sample_002.pcm
    ├── sample_003.pcm
    └── ...
```

The filenames (without `.pcm` extension) become your `sample_id` values.

Sources: [scripts/create_hf_dataset.py:83-97]()

---

## Ground Truth JSONL Format

The `create_hf_dataset.py` script expects a JSONL (JSON Lines) file containing metadata for each audio sample.

### Required JSONL Structure

**JSONL File Format**

```mermaid
graph TB
    subgraph "ground_truth.jsonl"
        Header["Line 1: Header Record<br/>{type: 'header', model: string, run_id: string}"]
        Sample1["Line 2: Sample Record<br/>{type: 'sample', sample_id: string, ...}"]
        Sample2["Line 3: Sample Record"]
        SampleN["Line N: Sample Record"]
    end
    
    subgraph "Sample Record Fields (Required)"
        SampleID["sample_id: string<br/>Matches .pcm filename"]
        Duration["duration_seconds: float<br/>Audio length in seconds"]
        Transcript["transcription: string<br/>Ground truth text"]
    end
    
    subgraph "Sample Record Fields (Optional)"
        OrigTrans["original_transcription: string<br/>AI-generated before correction"]
        Verified["verified_by: string<br/>'human' or 'ai'"]
        Timestamp["verified_at: string<br/>ISO timestamp"]
        Notes["notes: string<br/>Review notes"]
    end
    
    Header --> Sample1
    Sample1 --> Sample2
    Sample2 --> SampleN
    
    Sample1 -.-> SampleID
    Sample1 -.-> Duration
    Sample1 -.-> Transcript
    Sample1 -.-> OrigTrans
    Sample1 -.-> Verified
    Sample1 -.-> Timestamp
    Sample1 -.-> Notes
```

### Example JSONL File

```jsonl
{"type": "header", "model": "custom-v1", "run_id": "2026-01-15_custom_dataset", "timestamp": "2026-01-15T10:00:00Z"}
{"type": "sample", "sample_id": "sample_001", "duration_seconds": 8.5, "transcription": "This is the first sample transcription."}
{"type": "sample", "sample_id": "sample_002", "duration_seconds": 12.3, "transcription": "Another sample with different content.", "verified_by": "human"}
{"type": "sample", "sample_id": "sample_003", "duration_seconds": 5.7, "transcription": "Short sample for testing."}
```

### Creating the JSONL File

**Python script example:**

```python
import json
from pathlib import Path

# Your audio files and transcriptions
samples = [
    ("sample_001.pcm", 8.5, "This is the first sample transcription."),
    ("sample_002.pcm", 12.3, "Another sample with different content."),
    ("sample_003.pcm", 5.7, "Short sample for testing."),
]

with open("ground_truth.jsonl", "w") as f:
    # Write header
    header = {
        "type": "header",
        "model": "custom-v1",
        "run_id": "2026-01-15_custom_dataset",
        "timestamp": "2026-01-15T10:00:00Z"
    }
    f.write(json.dumps(header) + "\n")
    
    # Write samples
    for filename, duration, transcription in samples:
        sample_id = filename.replace(".pcm", "")
        record = {
            "type": "sample",
            "sample_id": sample_id,
            "duration_seconds": duration,
            "transcription": transcription
        }
        f.write(json.dumps(record) + "\n")
```

Sources: [scripts/create_hf_dataset.py:54-67]()

---

## Running the Dataset Creation Script

### Script Location and Usage

The `create_hf_dataset.py` script is located at [scripts/create_hf_dataset.py]() and packages PCM audio files with JSONL metadata into a HuggingFace dataset.

**Basic usage:**

```bash
uv run python scripts/create_hf_dataset.py
```

**With custom paths:**

```bash
uv run python scripts/create_hf_dataset.py \
    --ground-truth path/to/ground_truth.jsonl \
    --audio-dir path/to/audio \
    --output my_custom_dataset
```

### Command-Line Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--ground-truth` | `ground_truth.jsonl` | Path to JSONL metadata file |
| `--audio-dir` | `stt_benchmark_data/audio` | Directory containing `.pcm` files |
| `--output` | `stt_benchmark_dataset` | Output directory for HuggingFace dataset |

Sources: [scripts/create_hf_dataset.py:22-40]()

### Script Execution Flow

**Dataset Creation Process**

```mermaid
graph TB
    ParseArgs["parse arguments<br/>ArgumentParser"]
    ValidatePaths["validate paths exist<br/>ground_truth_path.exists()<br/>audio_dir.exists()"]
    
    subgraph "Parse JSONL"
        OpenFile["open ground_truth.jsonl"]
        ReadLines["iterate lines"]
        ParseHeader["parse header record<br/>type == 'header'"]
        ParseSamples["parse sample records<br/>type == 'sample'"]
    end
    
    subgraph "Build Dataset Rows"
        InitDict["initialize data dict<br/>{sample_id: [], audio: [], ...}"]
        IterSamples["for each sample"]
        FindPCM["locate .pcm file<br/>audio_dir / f'{sample_id}.pcm'"]
        ReadPCM["read PCM bytes<br/>np.frombuffer(dtype=int16)"]
        ConvertFloat["convert to float32<br/>/ 32768.0"]
        AppendData["append to data arrays"]
    end
    
    subgraph "Create HuggingFace Dataset"
        DefineFeatures["define Features schema<br/>sample_id: Value('string')<br/>audio: Audio(16000)<br/>duration_seconds: Value('float64')<br/>transcription: Value('string')"]
        CreateDataset["Dataset.from_dict(data, features)"]
        SaveDisk["dataset.save_to_disk(output_dir)"]
    end
    
    ParseArgs --> ValidatePaths
    ValidatePaths --> OpenFile
    OpenFile --> ReadLines
    ReadLines --> ParseHeader
    ReadLines --> ParseSamples
    
    ParseSamples --> InitDict
    InitDict --> IterSamples
    IterSamples --> FindPCM
    FindPCM -->|exists| ReadPCM
    FindPCM -->|missing| Skip["skip & count<br/>print warning"]
    ReadPCM --> ConvertFloat
    ConvertFloat --> AppendData
    Skip --> IterSamples
    AppendData --> IterSamples
    
    AppendData --> DefineFeatures
    DefineFeatures --> CreateDataset
    CreateDataset --> SaveDisk
```

Sources: [scripts/create_hf_dataset.py:42-121]()

### PCM Audio Conversion Details

The script reads 16-bit signed PCM data and converts it to normalized float32 arrays for compatibility with the HuggingFace `Audio` feature:

```python
# From create_hf_dataset.py:89-91
pcm_bytes = pcm_path.read_bytes()
audio_array = np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32) / 32768.0
```

**Conversion formula:**
- Input: 16-bit signed integers (range: -32768 to 32767)
- Output: float32 (range: -1.0 to 1.0)
- Conversion: `float_value = int16_value / 32768.0`

Sources: [scripts/create_hf_dataset.py:89-96]()

---

## Dataset Schema and Features

### HuggingFace Dataset Structure

The created dataset uses the `datasets` library's `Features` API to define the schema:

**Feature Definitions**

```python
# From create_hf_dataset.py:102-109
features = Features({
    "sample_id": Value("string"),
    "audio": Audio(sampling_rate=16000),
    "duration_seconds": Value("float64"),
    "transcription": Value("string"),
})
```

| Feature | Type | Description |
|---------|------|-------------|
| `sample_id` | `Value("string")` | Unique identifier matching `.pcm` filename |
| `audio` | `Audio(sampling_rate=16000)` | Audio array with automatic resampling support |
| `duration_seconds` | `Value("float64")` | Audio duration in seconds |
| `transcription` | `Value("string")` | Ground truth transcription text |

### Dataset File Structure

After running the script, the output directory contains:

```
stt_benchmark_dataset/
├── dataset_info.json       # Metadata about features and splits
├── data-00000-of-00001.arrow  # Arrow format data file
└── state.json             # Dataset state information
```

**Example `dataset_info.json`:**

```json
{
  "features": {
    "sample_id": {"dtype": "string", "_type": "Value"},
    "audio": {"sampling_rate": 16000, "_type": "Audio"},
    "duration_seconds": {"dtype": "float64", "_type": "Value"},
    "transcription": {"dtype": "string", "_type": "Value"}
  },
  "num_rows": 1000,
  "splits": {"train": {"num_rows": 1000}}
}
```

Sources: [scripts/create_hf_dataset.py:101-117]()

---

## Using Custom Datasets

### Loading Datasets Locally

**Option 1: Load from disk**

```python
from datasets import Dataset

# Load your custom dataset
dataset = Dataset.load_from_disk("stt_benchmark_dataset")

# Access samples
print(f"Total samples: {len(dataset)}")
first_sample = dataset[0]
print(f"Sample ID: {first_sample['sample_id']}")
print(f"Duration: {first_sample['duration_seconds']}s")
print(f"Transcription: {first_sample['transcription']}")
```

**Option 2: Integrate with DatasetDownloader**

The `DatasetDownloader` class (used by the `download` command) can be configured to load from local paths. Modify the dataset loading configuration to point to your custom dataset directory instead of the default HuggingFace remote dataset.

### Publishing to HuggingFace Hub

To share your dataset or use it with the standard `download` command:

```python
from datasets import Dataset

# Load your dataset
dataset = Dataset.load_from_disk("stt_benchmark_dataset")

# Push to HuggingFace Hub (requires authentication)
dataset.push_to_hub("your-username/your-dataset-name")
```

**Then download in the benchmark:**

```bash
# Configure to use your HuggingFace dataset
# (requires modifying DatasetDownloader configuration)
uv run stt-benchmark download \
    --num-samples 1000 \
    --dataset your-username/your-dataset-name
```

---

## Integration with Benchmark Workflow

### Custom Dataset Benchmarking Flow

```mermaid
graph TB
    subgraph "1. Prepare Custom Data"
        AudioConv["Convert audio to<br/>16kHz PCM format"]
        CreateJSONL["Create ground_truth.jsonl<br/>with transcriptions"]
    end
    
    subgraph "2. Create Dataset"
        RunScript["uv run python scripts/create_hf_dataset.py<br/>--ground-truth ground_truth.jsonl<br/>--audio-dir stt_benchmark_data/audio<br/>--output my_dataset"]
        DatasetCreated["my_dataset/<br/>HuggingFace format"]
    end
    
    subgraph "3. Load to Benchmark System"
        Option1["Option A:<br/>Load locally in code"]
        Option2["Option B:<br/>Push to HuggingFace Hub"]
        LoadSamples["Samples registered<br/>in results.db"]
    end
    
    subgraph "4. Standard Benchmark Workflow"
        RunBench["uv run stt-benchmark run<br/>--services deepgram,openai"]
        CalcWER["uv run stt-benchmark wer"]
        GenReport["uv run stt-benchmark report"]
    end
    
    AudioConv --> CreateJSONL
    CreateJSONL --> RunScript
    RunScript --> DatasetCreated
    
    DatasetCreated --> Option1
    DatasetCreated --> Option2
    Option1 --> LoadSamples
    Option2 --> LoadSamples
    
    LoadSamples --> RunBench
    RunBench --> CalcWER
    CalcWER --> GenReport
```

### Ground Truth Considerations

**Important:** The JSONL file used with `create_hf_dataset.py` serves as the **initial ground truth** for your dataset. This ground truth is embedded in the HuggingFace dataset itself.

After loading the dataset into the benchmark system:

1. The `transcription` field becomes the ground truth in the `ground_truths` table
2. You can still use the iterative review workflow ([Ground Truth QA](#6.2)) to refine transcriptions
3. Updates via `ground-truth edit` or `ground-truth import` only affect the database, not the original dataset

**Recommendation:** Ensure your JSONL transcriptions are as accurate as possible before creating the dataset, as the dataset file becomes the source of truth for future benchmark runs.

Sources: [scripts/create_hf_dataset.py:54-96]()

---

## Example: Complete Custom Dataset Creation

### Step-by-Step Example

**Scenario:** You have 10 customer service audio recordings and want to benchmark STT accuracy for your domain.

**1. Prepare audio files:**

```bash
# Create audio directory
mkdir -p stt_benchmark_data/audio

# Convert recordings to PCM (16kHz, mono, 16-bit)
cd recordings/
for file in *.wav; do
    ffmpeg -i "$file" -ar 16000 -ac 1 -f s16le \
        -acodec pcm_s16le "../stt_benchmark_data/audio/${file%.wav}.pcm"
done
cd ..
```

**2. Create ground truth JSONL:**

```python
# create_ground_truth.py
import json
from pathlib import Path

# Your transcriptions (in practice, from human transcribers or careful review)
transcriptions = {
    "recording_001": ("Thank you for calling customer support.", 3.2),
    "recording_002": ("I need help resetting my password.", 4.1),
    "recording_003": ("Can you check my order status?", 3.8),
    # ... 7 more samples
}

with open("ground_truth.jsonl", "w") as f:
    # Header
    f.write(json.dumps({
        "type": "header",
        "model": "human-transcribed",
        "run_id": "customer_service_v1",
        "timestamp": "2026-01-15T14:30:00Z"
    }) + "\n")
    
    # Samples
    for sample_id, (text, duration) in transcriptions.items():
        f.write(json.dumps({
            "type": "sample",
            "sample_id": sample_id,
            "duration_seconds": duration,
            "transcription": text,
            "verified_by": "human"
        }) + "\n")
```

**3. Run dataset creation:**

```bash
# Execute the script
uv run python scripts/create_hf_dataset.py \
    --ground-truth ground_truth.jsonl \
    --audio-dir stt_benchmark_data/audio \
    --output customer_service_dataset

# Expected output:
# Found 10 samples in ground truth
#   Model: human-transcribed
#   Run ID: customer_service_v1
# Created dataset with 10 samples
# Saved to customer_service_dataset/
```

**4. Verify dataset:**

```python
from datasets import Dataset

dataset = Dataset.load_from_disk("customer_service_dataset")
print(f"Dataset contains {len(dataset)} samples")
print(dataset.features)
print(dataset[0])
```

**5. Use in benchmark:**

Load samples into your database and run the standard workflow ([Complete Benchmarking Workflow](#6.1)).

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "Error: ground_truth.jsonl not found" | Incorrect path | Verify file exists with `ls ground_truth.jsonl` |
| "Warning: sample_xyz.pcm not found, skipping" | Missing audio file | Ensure all sample_ids in JSONL have corresponding `.pcm` files |
| "Skipped N samples (missing audio files)" | Filename mismatch | Check that JSONL `sample_id` matches `.pcm` filename (without extension) |
| Audio sounds distorted | Wrong PCM format | Ensure conversion uses `-ar 16000 -ac 1 -f s16le -acodec pcm_s16le` |
| Dataset loads but audio is silent | Normalization issue | Check audio conversion in [scripts/create_hf_dataset.py:89-91]() |

### Validation Script

**Validate your setup before creating the dataset:**

```python
import json
from pathlib import Path

audio_dir = Path("stt_benchmark_data/audio")
jsonl_file = Path("ground_truth.jsonl")

# Parse JSONL
sample_ids = set()
with open(jsonl_file) as f:
    for line in f:
        record = json.loads(line)
        if record.get("type") == "sample":
            sample_ids.add(record["sample_id"])

# Check PCM files exist
pcm_files = {p.stem for p in audio_dir.glob("*.pcm")}
missing = sample_ids - pcm_files
extra = pcm_files - sample_ids

print(f"JSONL samples: {len(sample_ids)}")
print(f"PCM files: {len(pcm_files)}")
if missing:
    print(f"Missing PCM files: {missing}")
if extra:
    print(f"Extra PCM files (not in JSONL): {extra}")
if not missing and not extra:
    print("✓ All samples validated")
```

Sources: [scripts/create_hf_dataset.py:82-99]()

---

## Advanced: Dataset Versioning

For production benchmarks, maintain version control over your custom datasets:

**1. Directory structure:**

```
custom_datasets/
├── v1/
│   ├── ground_truth.jsonl
│   ├── audio/
│   └── dataset/
├── v2/
│   ├── ground_truth.jsonl
│   ├── audio/
│   └── dataset/
└── README.md (changelog)
```

**2. Version metadata in JSONL header:**

```jsonl
{"type": "header", "model": "human-v2", "run_id": "dataset_v2_20260115", "version": "2.0", "changes": "Added 50 new samples, corrected 3 transcriptions"}
```

**3. HuggingFace Hub versioning:**

```python
# Tag specific versions when pushing
dataset.push_to_hub("your-username/dataset-name", commit_message="v2.0: Added medical terminology samples")
```

This allows you to track benchmark results across dataset versions and understand how improvements in ground truth quality affect service evaluations.

---

Sources: [scripts/create_hf_dataset.py:1-121](), [docs/cli.md:1-642]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/stt_benchmark/__init__.py](src/stt_benchmark/__init__.py)

</details>



This document provides a detailed technical overview of the STT Benchmark system architecture, including core design patterns, component interactions, and data flow. For information about the directory structure and Python module organization, see [Package Structure](#10.4). For setting up a development environment, see [Development Setup](#10.3).

## Overview

The STT Benchmark system is built on the Pipecat framework and follows a **pipeline-based architecture** with the **observer pattern** for metric collection. The core design separates concerns across three layers:

1. **Pipeline Layer**: Manages audio streaming and frame-based communication using Pipecat's `PipelineTask`
2. **Service Layer**: Integrates STT services, AI models (Gemini/Claude), and external APIs
3. **Persistence Layer**: Provides database abstraction with SQLite for result storage

The architecture prioritizes **modularity** (adding new STT services requires minimal code), **isolation** (test database never affects production), and **observability** (metrics and transcriptions captured via observer pattern without coupling).

**Sources**: [README.md:222-241]()

---

## Core Design Patterns

### Observer Pattern for Metric Collection

The system uses Pipecat's observer pattern to decouple metric collection from STT service execution. This allows the benchmarking logic to remain independent of which STT service is being tested.

**Observer Pattern Implementation**

```mermaid
graph TB
    subgraph "PipelineTask"
        Pipeline["PipelineTask<br/>(orchestrator)"]
        Observers["observers: List[FrameProcessor]"]
    end
    
    subgraph "Frame Producers"
        SyntheticInput["SyntheticInput<br/>(Transport)"]
        VAD["Silero VAD<br/>(Frame Processor)"]
        STTService["STT Service<br/>(e.g., Deepgram, OpenAI)"]
    end
    
    subgraph "Frame Observers"
        MetricsCollector["MetricsCollector<br/>(observer)"]
        TranscriptionCollector["TranscriptionCollector<br/>(observer)"]
    end
    
    subgraph "Frame Types"
        AudioFrame["AudioRawFrame<br/>(PCM audio)"]
        VADFrame["VADUserStoppedSpeakingFrame<br/>(speech end signal)"]
        TranscriptFrame["TranscriptionFrame<br/>(partial/final text)"]
        MetricsFrame["TTFSMetricsFrame<br/>(latency data)"]
    end
    
    Pipeline --> Observers
    Observers --> MetricsCollector
    Observers --> TranscriptionCollector
    
    SyntheticInput -->|emits| AudioFrame
    VAD -->|consumes AudioFrame<br/>emits| VADFrame
    STTService -->|consumes AudioFrame<br/>emits| TranscriptFrame
    STTService -->|emits| MetricsFrame
    
    VADFrame -->|observed by| MetricsCollector
    TranscriptFrame -->|observed by| MetricsCollector
    TranscriptFrame -->|observed by| TranscriptionCollector
    MetricsFrame -->|observed by| MetricsCollector
    
    MetricsCollector -->|stores| TTFSData["TTFS calculation<br/>(speech_end_time → final transcript)"]
    TranscriptionCollector -->|stores| TranscriptData["Final transcription text"]
```

**Key architectural benefits**:
- **Decoupling**: STT services don't need to know about benchmarking logic
- **Extensibility**: New metrics can be collected by adding observers without modifying services
- **Composability**: Same observer can track multiple services in sequence

**Sources**: [README.md:222-241]()

---

## Pipeline Architecture

### Frame-Based Communication

The system uses **frame-based communication** where all data flows through the pipeline as typed frame objects. This design is inherited from Pipecat's architecture.

**Frame Flow Through Pipeline**

```mermaid
graph LR
    subgraph "Audio Input Stage"
        AudioFile["Audio File<br/>(16kHz PCM)"]
        SyntheticInput["SyntheticInput Transport"]
    end
    
    subgraph "Processing Stage"
        VAD["Silero VAD"]
        STT["STT Service<br/>(streaming)"]
    end
    
    subgraph "Collection Stage"
        MetricsObs["MetricsCollector"]
        TranscriptObs["TranscriptionCollector"]
    end
    
    subgraph "Storage Stage"
        DB["Database<br/>(benchmark_results table)"]
    end
    
    AudioFile -->|load| SyntheticInput
    SyntheticInput -->|"AudioRawFrame<br/>(real-time pace)"| VAD
    SyntheticInput -->|"AudioRawFrame"| STT
    
    VAD -->|"VADUserStartedSpeakingFrame"| MetricsObs
    VAD -->|"VADUserStoppedSpeakingFrame<br/>(stores stop_secs)"| MetricsObs
    
    STT -->|"TranscriptionFrame<br/>(is_final=False)"| TranscriptObs
    STT -->|"TranscriptionFrame<br/>(is_final=True)"| TranscriptObs
    STT -->|"TranscriptionFrame<br/>(is_final=True)"| MetricsObs
    STT -->|"TTFSMetricsFrame<br/>(optional)"| MetricsObs
    
    TranscriptObs -->|"final transcription"| DB
    MetricsObs -->|"ttfb_seconds calculation"| DB
```

**Frame type responsibilities**:
- `AudioRawFrame`: Carries PCM audio data at real-time pace (16kHz)
- `VADUserStoppedSpeakingFrame`: Signals speech end with configurable `stop_secs` delay (default 0.2s)
- `TranscriptionFrame`: Carries transcription text with `is_final` flag
- `TTFSMetricsFrame`: Carries pre-calculated TTFS values (service-specific)

**TTFS Calculation Logic**:
```
speech_end_time = VADUserStoppedSpeakingFrame.timestamp - VAD.stop_secs
final_transcript_time = final TranscriptionFrame receipt time
ttfb_seconds = final_transcript_time - speech_end_time
```

**Sources**: [README.md:98-127]()

---

## Component Architecture

### PipelineTask Component Hierarchy

```mermaid
graph TB
    subgraph "BenchmarkRunner"
        Runner["BenchmarkRunner<br/>(src/stt_benchmark/runner/)"]
        RunMethod["run_benchmark() method"]
    end
    
    subgraph "PipelineTask Construction"
        TaskFactory["create_pipeline_task()"]
        Transport["SyntheticInput Transport"]
        Service["STT Service instance<br/>(from pipecat-ai)"]
        Observers["Observer instances"]
    end
    
    subgraph "Observers Implementation"
        MetricsCollector["MetricsCollector<br/>- Captures VAD events<br/>- Captures final TranscriptionFrame<br/>- Calculates TTFS"]
        TranscriptionCollector["TranscriptionCollector<br/>- Captures final transcription text<br/>- Stores in memory"]
    end
    
    subgraph "Storage Layer"
        DBManager["DatabaseManager<br/>(src/stt_benchmark/storage/)"]
        BenchmarkTable["benchmark_results table"]
    end
    
    Runner --> RunMethod
    RunMethod --> TaskFactory
    
    TaskFactory --> Transport
    TaskFactory --> Service
    TaskFactory --> Observers
    
    Observers --> MetricsCollector
    Observers --> TranscriptionCollector
    
    TaskFactory -->|"PipelineTask(transport, [Service], observers)"| PipelineExecution["Pipeline Execution"]
    
    PipelineExecution -->|"await task.run()"| FrameProcessing["Frame Processing"]
    
    FrameProcessing --> MetricsCollector
    FrameProcessing --> TranscriptionCollector
    
    MetricsCollector -->|"get_metrics()"| Runner
    TranscriptionCollector -->|"get_transcription()"| Runner
    
    Runner --> DBManager
    DBManager --> BenchmarkTable
```

**Component responsibilities**:

| Component | Responsibility | Key Methods |
|-----------|---------------|-------------|
| `BenchmarkRunner` | Orchestrates benchmark execution for samples | `run_benchmark(sample, service)` |
| `PipelineTask` | Manages frame flow and observer notifications | `run()`, inherited from Pipecat |
| `SyntheticInput` | Streams audio at real-time pace with VAD | `write_frames()`, from Pipecat |
| `MetricsCollector` | Observes frames to calculate TTFS | `process_frame()`, `get_metrics()` |
| `TranscriptionCollector` | Captures final transcription text | `process_frame()`, `get_transcription()` |
| `DatabaseManager` | Abstracts SQLite operations | `save_benchmark_result()`, `get_sample()` |

**Sources**: [README.md:222-241]()

---

## Database Architecture

### Multi-Database Isolation Strategy

The system uses two completely separate SQLite databases to enable safe testing without affecting production benchmarks.

**Database Isolation Implementation**

```mermaid
graph TB
    subgraph "CLI Layer"
        Command["CLI Command<br/>(download, run, wer, etc.)"]
        TestFlag["--test flag"]
    end
    
    subgraph "Configuration Layer"
        ConfigService["get_config() function"]
        TestMode["config.test_mode: bool"]
    end
    
    subgraph "Database Manager Layer"
        DBManager["DatabaseManager class"]
        DBPath["db_path property"]
    end
    
    subgraph "Production Database"
        ProdDB["results.db<br/>(stt_benchmark_data/)"]
        ProdTables["Tables:<br/>- samples<br/>- benchmark_results<br/>- ground_truths<br/>- wer_metrics<br/>- semantic_wer_traces"]
    end
    
    subgraph "Test Database"
        TestDB["test_results.db<br/>(stt_benchmark_data/)"]
        TestTables["Tables:<br/>- samples (copied)<br/>- benchmark_results<br/>- ground_truths (import)<br/>- wer_metrics<br/>- semantic_wer_traces"]
    end
    
    subgraph "Shared Filesystem"
        AudioFiles["audio/ directory<br/>(PCM files referenced by both DBs)"]
        GTRuns["ground_truth_runs/ directory<br/>(JSONL files)"]
    end
    
    Command --> TestFlag
    TestFlag --> ConfigService
    ConfigService --> TestMode
    
    TestMode -->|"test_mode=False"| DBPath
    TestMode -->|"test_mode=True"| DBPath
    
    DBPath -->|"False"| DBManager
    DBPath -->|"True"| DBManager
    
    DBManager -->|"test_mode=False"| ProdDB
    DBManager -->|"test_mode=True"| TestDB
    
    ProdDB --> ProdTables
    TestDB --> TestTables
    
    ProdTables -.->|"references (file_path)"| AudioFiles
    TestTables -.->|"references (file_path)"| AudioFiles
    
    GTRuns -.->|"can import to either DB"| ProdTables
    GTRuns -.->|"can import to either DB"| TestTables
```

**Database schema consistency**:
Both databases use identical schema definitions, ensuring that all operations (queries, inserts, updates) work transparently regardless of which database is active. The schema is created using the same SQLite table definitions.

**Key isolation guarantees**:
1. **Complete separation**: No queries cross database boundaries
2. **Automatic selection**: Database choice is determined solely by `--test` flag
3. **Schema parity**: Both databases maintain identical table structures
4. **Filesystem sharing**: Audio files stored once, referenced by both databases

**Critical design note**: When using `--test` for the first time, samples are automatically copied from production to test database, but ground truth must be imported separately. This is intentional to prevent accidental data mixing.

**Sources**: High-level diagrams (Diagram 3: Multi-Database Architecture)

---

## Service Integration Architecture

### STT Service Abstraction Layer

The system integrates 20+ STT services through the pipecat-ai framework, which provides a unified interface for diverse API providers.

**Service Integration Hierarchy**

```mermaid
graph TB
    subgraph "Benchmark Application"
        CLI["stt-benchmark CLI"]
        ServiceConfig["Service Configuration<br/>(--services flag)"]
        ServiceFactory["Service Factory<br/>(creates STT instances)"]
    end
    
    subgraph "pipecat-ai Abstraction Layer"
        BaseSTT["STTService<br/>(abstract base class)"]
        
        subgraph "Streaming Services"
            DeepgramSTT["DeepgramSTTService"]
            OpenAISTT["OpenAISTTService"]
            AzureSTT["AzureSTTService"]
            AssemblySTT["AssemblyAISTTService"]
        end
        
        subgraph "Non-Streaming Services"
            GroqSTT["GroqSTTService"]
            WhisperSTT["WhisperSTTService"]
        end
    end
    
    subgraph "External STT APIs"
        DeepgramAPI["Deepgram API<br/>(WebSocket)"]
        OpenAIAPI["OpenAI API<br/>(WebSocket)"]
        AzureAPI["Azure Speech API<br/>(WebSocket)"]
        GroqAPI["Groq API<br/>(HTTP)"]
    end
    
    subgraph "Configuration Management"
        EnvFile[".env file<br/>(API keys)"]
        EnvVars["Environment Variables<br/>(DEEPGRAM_API_KEY, etc.)"]
    end
    
    CLI --> ServiceConfig
    ServiceConfig --> ServiceFactory
    
    ServiceFactory --> BaseSTT
    
    BaseSTT --> DeepgramSTT
    BaseSTT --> OpenAISTT
    BaseSTT --> AzureSTT
    BaseSTT --> AssemblySTT
    BaseSTT --> GroqSTT
    BaseSTT --> WhisperSTT
    
    DeepgramSTT --> DeepgramAPI
    OpenAISTT --> OpenAIAPI
    AzureSTT --> AzureAPI
    GroqSTT --> GroqAPI
    
    EnvFile --> EnvVars
    EnvVars --> DeepgramSTT
    EnvVars --> OpenAISTT
    EnvVars --> AzureSTT
```

**Service abstraction benefits**:
- **Uniform interface**: All STT services expose identical frame-based API
- **Configuration isolation**: Service-specific parameters handled by pipecat-ai
- **Error handling**: Service failures isolated and recorded per-sample
- **Extensibility**: Adding new services requires only updating pipecat-ai dependency

**Service instance creation pattern**:
```python
# Conceptual example (actual implementation in pipecat-ai)
service = service_factory.create(
    service_name="deepgram",  # From CLI --services flag
    api_key=env_vars["DEEPGRAM_API_KEY"],
    model="nova-2",  # Service-specific config
    language="en"
)
```

**Sources**: [pyproject.toml:23-24](), High-level diagrams (Diagram 4: External Service Integration)

---

## AI Service Integration

### Ground Truth and WER Evaluation Services

The system integrates two specialized AI services for quality assurance: Google Gemini for ground truth generation and Anthropic Claude for semantic WER evaluation.

**AI Service Integration Architecture**

```mermaid
graph TB
    subgraph "Ground Truth Generation Flow"
        GTCommand["ground-truth command"]
        GeminiClient["GeminiTranscriber class<br/>(src/stt_benchmark/ground_truth/)"]
        GeminiAPI["Google Gemini API<br/>(gemini-2.0-flash-exp)"]
        
        GTCommand --> GeminiClient
        GeminiClient -->|"upload audio + prompt"| GeminiAPI
        GeminiAPI -->|"transcription response"| GeminiClient
        GeminiClient --> GTStorage["ground_truths table<br/>(or JSONL file)"]
    end
    
    subgraph "Semantic WER Evaluation Flow"
        WERCommand["wer command"]
        WERCalculator["SemanticWERCalculator class<br/>(src/stt_benchmark/wer/)"]
        ClaudeClient["Anthropic Claude Client<br/>(claude-3-5-sonnet)"]
        
        WERCommand --> WERCalculator
        WERCalculator -->|"load pairs"| WERInput["Ground truth +<br/>STT transcription"]
        WERInput --> ClaudeClient
        ClaudeClient -->|"semantic comparison prompt"| ClaudeAPI["Anthropic Claude API"]
        ClaudeAPI -->|"WER metrics + reasoning"| ClaudeClient
        ClaudeClient --> WERStorage["wer_metrics table +<br/>semantic_wer_traces table"]
    end
    
    subgraph "API Key Management"
        EnvFile[".env"]
        GeminiKey["GOOGLE_API_KEY"]
        ClaudeKey["ANTHROPIC_API_KEY"]
        
        EnvFile --> GeminiKey
        EnvFile --> ClaudeKey
        
        GeminiKey --> GeminiClient
        ClaudeKey --> ClaudeClient
    end
```

**Gemini integration characteristics**:
- **Purpose**: Generate high-quality reference transcriptions
- **Model**: `gemini-2.0-flash-exp` (optimized for audio understanding)
- **Input**: Audio file upload with transcription prompt
- **Output**: Plain text transcription
- **Storage**: Saved to `ground_truths` table or JSONL iteration files

**Claude integration characteristics**:
- **Purpose**: Semantic comparison of transcription pairs
- **Model**: `claude-3-5-sonnet` (optimized for nuanced text analysis)
- **Input**: Structured prompt with ground truth and hypothesis texts
- **Output**: JSON with WER metrics (substitutions, deletions, insertions) and reasoning
- **Storage**: Metrics in `wer_metrics`, full reasoning traces in `semantic_wer_traces`

**Semantic evaluation prompt structure** (conceptual):
```
Reference: <ground_truth_text>
Hypothesis: <stt_transcription>

Task: Compare these transcriptions semantically.
Ignore: punctuation, capitalization, contractions, filler words
Count as errors: meaning changes, hallucinations, wrong names/numbers

Output JSON: {
  "substitutions": <count>,
  "deletions": <count>,
  "insertions": <count>,
  "reasoning": "<explanation>"
}
```

**Sources**: [pyproject.toml:41-44](), [README.md:129-143](), High-level diagrams (Diagram 7: Semantic WER Evaluation)

---

## CLI Architecture

### Command Structure and Dependency Flow

The CLI follows a modular command structure where each command maps to a specific functional module. Commands can be executed independently but follow recommended dependency sequences.

**CLI Command Module Mapping**

```mermaid
graph TB
    subgraph "CLI Entry Point"
        MainApp["stt-benchmark CLI<br/>(src/stt_benchmark/cli/main.py)"]
    end
    
    subgraph "Command Modules"
        DownloadCmd["download.py<br/>DatasetDownloader"]
        RunCmd["run.py<br/>BenchmarkRunner"]
        GTCmd["ground_truth.py<br/>GeminiTranscriber"]
        WERCmd["wer.py<br/>SemanticWERCalculator"]
        ReportCmd["report.py<br/>Statistics + Visualization"]
        ExportCmd["export.py<br/>Export Package Generator"]
    end
    
    subgraph "Core Logic Modules"
        DatasetMod["src/stt_benchmark/dataset/<br/>dataset_downloader.py"]
        RunnerMod["src/stt_benchmark/runner/<br/>benchmark_runner.py"]
        GTMod["src/stt_benchmark/ground_truth/<br/>gemini_transcriber.py"]
        WERMod["src/stt_benchmark/wer/<br/>semantic_wer.py"]
        AnalysisMod["src/stt_benchmark/analysis/<br/>statistics.py, pareto.py"]
    end
    
    subgraph "Storage Layer"
        DBMgr["src/stt_benchmark/storage/<br/>database_manager.py"]
        DBSchema["tables.py<br/>(schema definitions)"]
    end
    
    MainApp --> DownloadCmd
    MainApp --> RunCmd
    MainApp --> GTCmd
    MainApp --> WERCmd
    MainApp --> ReportCmd
    MainApp --> ExportCmd
    
    DownloadCmd --> DatasetMod
    RunCmd --> RunnerMod
    GTCmd --> GTMod
    WERCmd --> WERMod
    ReportCmd --> AnalysisMod
    ExportCmd --> AnalysisMod
    
    DatasetMod --> DBMgr
    RunnerMod --> DBMgr
    GTMod --> DBMgr
    WERMod --> DBMgr
    AnalysisMod --> DBMgr
    
    DBMgr --> DBSchema
```

**Command execution patterns**:

| Command | Module | Primary Dependencies | Database Operations |
|---------|--------|---------------------|---------------------|
| `download` | `dataset_downloader.py` | HuggingFace datasets | INSERT samples, write audio files |
| `run` | `benchmark_runner.py` | Pipecat, STT services | SELECT samples, INSERT benchmark_results |
| `ground-truth` | `gemini_transcriber.py` | Google Gemini API | SELECT samples, INSERT/UPDATE ground_truths |
| `wer` | `semantic_wer.py` | Anthropic Claude API | SELECT ground_truths + benchmark_results, INSERT wer_metrics |
| `report` | `statistics.py`, `pareto.py` | Matplotlib (optional) | SELECT all tables (read-only) |
| `export` | Export logic | None | SELECT samples + benchmark_results + wer_metrics (read-only) |

**Shared infrastructure**:
- All commands use `DatabaseManager` for storage operations
- All commands respect `--test` flag for database selection
- All commands use `get_config()` for environment variables and settings
- Error handling and logging via `loguru`

**Sources**: [pyproject.toml:61-62](), High-level diagrams (Diagram 2: CLI Command Dependency Graph)

---

## Data Flow Architecture

### End-to-End Benchmarking Data Flow

This diagram traces data flow from audio sample acquisition through final visualization, showing how data transforms and accumulates across the system.

**Complete Data Flow Pipeline**

```mermaid
graph TB
    subgraph "Stage 1: Data Acquisition"
        HF["HuggingFace Dataset<br/>(pipecat-ai/smart-turn-data)"]
        Download["download command"]
        AudioFiles["Audio Files<br/>(stt_benchmark_data/audio/*.pcm)"]
        SamplesTable["samples table<br/>(id, file_path, duration)"]
        
        HF -->|"fetch metadata + audio"| Download
        Download -->|"write 16kHz PCM"| AudioFiles
        Download -->|"INSERT"| SamplesTable
    end
    
    subgraph "Stage 2: Benchmark Execution"
        Run["run command"]
        Pipeline["PipelineTask + Observers"]
        BenchmarkTable["benchmark_results table<br/>(sample_id, service_name,<br/>ttfb_seconds, transcription)"]
        
        SamplesTable -->|"SELECT samples"| Run
        AudioFiles -->|"read audio"| Pipeline
        Run --> Pipeline
        Pipeline -->|"TTFS + transcription"| BenchmarkTable
    end
    
    subgraph "Stage 3: Ground Truth Generation"
        GT["ground-truth command"]
        Gemini["Gemini API"]
        GTTable["ground_truths table<br/>(sample_id, transcription,<br/>corrected_transcription)"]
        JSONL["ground_truth_runs/*.jsonl<br/>(iteration files)"]
        
        SamplesTable -->|"SELECT samples"| GT
        AudioFiles -->|"upload audio"| Gemini
        GT --> Gemini
        Gemini -->|"transcription"| GTTable
        GT -.->|"optional: save iterations"| JSONL
    end
    
    subgraph "Stage 4: Accuracy Evaluation"
        WER["wer command"]
        Claude["Claude API"]
        WERTable["wer_metrics table<br/>(sample_id, service_name,<br/>wer, subs, dels, ins)"]
        TracesTable["semantic_wer_traces table<br/>(Claude reasoning)"]
        
        GTTable -->|"reference text"| WER
        BenchmarkTable -->|"hypothesis text"| WER
        WER --> Claude
        Claude -->|"WER metrics"| WERTable
        Claude -->|"reasoning traces"| TracesTable
    end
    
    subgraph "Stage 5: Analysis & Visualization"
        Report["report command"]
        Stats["Statistics Engine"]
        Tables["Comparison Tables<br/>(validation_summary.txt)"]
        CSV["CSV Export<br/>(validation_full.csv)"]
        Plot["Pareto Frontier Plot<br/>(PNG/interactive)"]
        
        BenchmarkTable -->|"TTFS data"| Stats
        WERTable -->|"WER data"| Stats
        Report --> Stats
        Stats --> Tables
        Stats --> CSV
        Stats --> Plot
    end
    
    style SamplesTable fill:#f9f9f9
    style BenchmarkTable fill:#f9f9f9
    style GTTable fill:#f9f9f9
    style WERTable fill:#f9f9f9
    style TracesTable fill:#f9f9f9
```

**Data transformations by stage**:

1. **Acquisition**: Raw audio → 16kHz PCM files + metadata records
2. **Execution**: PCM audio → TTFS measurements + raw transcriptions
3. **Ground Truth**: PCM audio → reference transcriptions (AI + optional human review)
4. **Evaluation**: (reference, hypothesis) pairs → semantic WER metrics
5. **Analysis**: Metrics → aggregated statistics + visualizations

**Data persistence characteristics**:
- All intermediate results stored in SQLite (enables re-running later stages)
- Audio files stored once, never modified
- Ground truth can be updated/corrected without re-running benchmarks
- WER can be recalculated without re-running benchmarks or ground truth generation

**Sources**: High-level diagrams (Diagram 1: Overall System Architecture), [README.md:203-220]()

---

## Testing Architecture

### Test Isolation and Database Copying

The system implements comprehensive isolation between test and production environments through a dual-database strategy with automatic sample synchronization.

**Test Environment Initialization Flow**

```mermaid
graph TB
    subgraph "First --test Execution"
        TestCmd["CLI command with --test flag"]
        CheckTestDB["Check if test_results.db exists"]
        CreateTestDB["Create test_results.db<br/>(empty schema)"]
        CopySamples["Copy samples table<br/>FROM results.db TO test_results.db"]
    end
    
    subgraph "Subsequent --test Executions"
        UseTestDB["Use existing test_results.db"]
        NoSync["No automatic sample sync<br/>(manual sync if needed)"]
    end
    
    subgraph "Production Database State"
        ProdDB["results.db"]
        ProdSamples["samples table<br/>(never modified by --test)"]
        ProdBenchmarks["benchmark_results table<br/>(never read/written by --test)"]
    end
    
    subgraph "Test Database State"
        TestDB["test_results.db"]
        TestSamples["samples table<br/>(copied from prod)"]
        TestBenchmarks["benchmark_results table<br/>(isolated test data)"]
        TestGT["ground_truths table<br/>(must import separately)"]
    end
    
    TestCmd --> CheckTestDB
    CheckTestDB -->|"does not exist"| CreateTestDB
    CreateTestDB --> CopySamples
    
    ProdDB --> ProdSamples
    ProdSamples -->|"one-time copy"| CopySamples
    CopySamples --> TestSamples
    
    CheckTestDB -->|"exists"| UseTestDB
    UseTestDB --> NoSync
    
    TestSamples --> TestBenchmarks
    
    ProdDB --> ProdBenchmarks
```

**Test isolation guarantees**:

| Aspect | Production | Test | Isolation Mechanism |
|--------|-----------|------|---------------------|
| Database file | `results.db` | `test_results.db` | Separate SQLite files |
| Sample data | Original | Copied (first run only) | One-way copy |
| Benchmark results | Production runs | Test runs | Completely separate tables |
| Ground truth | Production data | Must import separately | No automatic sync |
| WER metrics | Production calculations | Test calculations | Separate tables |
| Audio files | `stt_benchmark_data/audio/` | Same directory | Shared read-only access |

**Critical behavior**: Ground truth is NOT automatically copied to test database. Users must explicitly run `ground-truth` command with `--test` flag or import JSONL files to test database. This prevents accidental mixing of production and test reference data.

**Use cases for test database**:
1. **Service configuration testing**: Test new Pipecat settings without affecting production benchmarks
2. **Code changes**: Verify changes to benchmarking logic on subset of samples
3. **WER algorithm updates**: Test semantic WER prompt changes without re-running all STT benchmarks
4. **Development**: Safe environment for development and debugging

**Sources**: High-level diagrams (Diagram 3: Multi-Database Architecture)

---

## Concurrency and Async Architecture

### Async/Await Patterns

The system uses Python's `asyncio` for concurrent operations, particularly for I/O-bound tasks like API calls and audio streaming.

**Async Execution Patterns**

```mermaid
graph TB
    subgraph "CLI Command Layer (Sync)"
        CliMain["CLI main function<br/>(sync entry point)"]
        AsyncWrapper["asyncio.run() wrapper"]
    end
    
    subgraph "Async Execution Layer"
        RunBenchmark["async def run_benchmark()<br/>(benchmark_runner.py)"]
        
        subgraph "Parallel Sample Processing"
            Sample1["Process sample 1"]
            Sample2["Process sample 2"]
            SampleN["Process sample N"]
        end
        
        subgraph "Pipeline Execution (Pipecat)"
            PipelineRun["await pipeline_task.run()<br/>(async frame processing)"]
            STTAsync["Async STT API calls"]
            VADAsync["Async VAD processing"]
        end
    end
    
    subgraph "Database Layer (Async)"
        AsyncDB["aiosqlite operations<br/>(async database access)"]
    end
    
    CliMain --> AsyncWrapper
    AsyncWrapper --> RunBenchmark
    
    RunBenchmark --> Sample1
    RunBenchmark --> Sample2
    RunBenchmark --> SampleN
    
    Sample1 --> PipelineRun
    Sample2 --> PipelineRun
    SampleN --> PipelineRun
    
    PipelineRun --> STTAsync
    PipelineRun --> VADAsync
    
    RunBenchmark --> AsyncDB
```

**Concurrency characteristics**:
- **Samples processed sequentially**: Each sample runs to completion before next sample starts (prevents resource contention)
- **Pipeline operations async**: Within a sample, audio streaming, VAD, and STT operations run concurrently
- **Database operations async**: Uses `aiosqlite` for non-blocking database access
- **API calls async**: All external API calls (STT, Gemini, Claude) use async clients

**Performance considerations**:
- **Why sequential samples**: Ensures accurate TTFS measurement without cross-sample interference
- **Why async pipeline**: Enables real-time audio streaming with concurrent VAD and STT processing
- **Database async**: Prevents I/O blocking during batch operations (ground truth, WER calculation)

**Sources**: [pyproject.toml:32]() (aiosqlite dependency), Pipecat framework architecture

---

## Extension Points

### Adding New STT Services

The architecture supports adding new STT services with minimal code changes, leveraging pipecat-ai's abstraction layer.

**Service Addition Process**

1. **Update pipecat-ai dependency** in `pyproject.toml`:
   ```toml
   pipecat-ai[existing,new_service]>=0.0.101
   ```

2. **Add API key to `.env`**:
   ```
   NEW_SERVICE_API_KEY=your_key_here
   ```

3. **Service name mapping** (handled by pipecat-ai):
   - Service factory in pipecat-ai maps string names to service classes
   - No code changes needed in stt-benchmark if pipecat-ai supports the service

4. **Configuration** (if needed):
   - Service-specific parameters can be added to configuration layer
   - Example: model selection, language, sample rate

**No changes required in**:
- Observer implementations (metrics/transcription collectors)
- Database schema or queries
- TTFS calculation logic
- CLI command structure

**Sources**: [pyproject.toml:23-24](), [README.md:146-149]()

### Adding New Metrics

The observer pattern enables new metrics collection without modifying core pipeline logic.

**New Observer Implementation Pattern**

```mermaid
graph LR
    subgraph "New Metric Implementation"
        NewObserver["NewMetricCollector<br/>(custom observer class)"]
        FrameHandler["process_frame() method<br/>(handle specific frame types)"]
        MetricCalc["calculate_metric() method<br/>(compute custom metric)"]
        Storage["Store in database<br/>(new table or existing)"]
    end
    
    subgraph "Integration Points"
        ObserverList["Add to pipeline observers list"]
        DBSchema["Extend database schema<br/>(if new table needed)"]
        ReportCmd["Update report command<br/>(display new metric)"]
    end
    
    NewObserver --> FrameHandler
    FrameHandler --> MetricCalc
    MetricCalc --> Storage
    
    NewObserver --> ObserverList
    Storage --> DBSchema
    Storage --> ReportCmd
```

**Example custom metrics**:
- First-word latency (time to first partial transcript)
- Streaming consistency (variance in partial update intervals)
- Audio quality indicators (if STT service provides)
- Custom accuracy metrics (alternative WER calculations)

**Sources**: Observer pattern architecture section

---

## Summary

The STT Benchmark system architecture demonstrates several key design principles:

1. **Separation of Concerns**: Pipeline execution, metric collection, and persistence are cleanly separated
2. **Observer Pattern**: Enables extensible metric collection without coupling to STT services
3. **Database Isolation**: Dual-database strategy provides risk-free testing environment
4. **Frame-Based Communication**: Pipecat's frame model enables modular, composable processing
5. **Service Abstraction**: pipecat-ai layer enables testing 20+ services with unified interface
6. **Async Architecture**: Non-blocking I/O for API calls and database operations

These patterns enable the system to be both **production-grade** (accurate TTFS measurement, robust error handling) and **developer-friendly** (easy to add services, safe testing, clear extension points).

**Sources**: All sections above

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [src/stt_benchmark/__init__.py](src/stt_benchmark/__init__.py)

</details>



This page covers setting up a development environment for contributing to the STT Benchmark project. It includes prerequisites, installation, running tests, code quality tools, and understanding the project structure.

For information about using the tool (not developing it), see [Getting Started](#2). For details on the package organization and module responsibilities, see [Package Structure](#10.4).

---

## Prerequisites

The STT Benchmark project requires:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.10 - 3.12 | Core runtime (3.13 not yet supported) |
| uv | Latest | Fast Python package installer and virtual environment manager |
| Git | Any recent version | Version control |

The Python version constraint is specified in [pyproject.toml:6]() as `requires-python = ">=3.10,<3.13"`.

**Installing uv:**

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Using pip (alternative)
pip install uv
```

Sources: [pyproject.toml:6]()

---

## Initial Setup

### 1. Clone the Repository

```bash
git clone https://github.com/pipecat-ai/stt-benchmark.git
cd stt-benchmark
```

### 2. Create Virtual Environment

The project uses uv for dependency management. The virtual environment is automatically ignored by git via [.gitignore:6]() (`.venv` pattern).

```bash
# Create and activate virtual environment
uv venv

# Activate (Unix/macOS)
source .venv/bin/activate

# Activate (Windows)
.venv\Scripts\activate
```

### 3. Install Dependencies

The project defines three dependency groups in [pyproject.toml:22-59]():

| Group | Installation Command | Purpose |
|-------|---------------------|---------|
| Core | `uv pip install -e .` | Runtime dependencies for benchmarking |
| Dev | `uv pip install -e ".[dev]"` | Testing and code quality tools |
| Viz | `uv pip install -e ".[viz]"` | Matplotlib for Pareto plots |

**Install all dependencies for development:**

```bash
uv pip install -e ".[dev,viz]"
```

This installs:
- **Core dependencies**: pipecat-ai with all STT providers, datasets, anthropic, google-genai, typer, rich, etc. ([pyproject.toml:22-48]())
- **Dev dependencies**: pytest, pytest-asyncio, ruff, mypy ([pyproject.toml:51-56]())
- **Viz dependencies**: matplotlib, adjusttext ([pyproject.toml:57-59]())

### 4. Verify Installation

```bash
# Verify CLI is available
stt-benchmark --help

# Check version
python -c "import stt_benchmark; print(stt_benchmark.__version__)"
```

The CLI entry point is defined in [pyproject.toml:62]() as `stt-benchmark = "stt_benchmark.cli.main:app"`.

Sources: [.gitignore:6](), [pyproject.toml:6](), [pyproject.toml:22-62](), [src/stt_benchmark/__init__.py:1-4]()

---

## Development Workflow

```mermaid
graph TB
    subgraph "Local Development"
        Clone["Clone repository"]
        Setup["uv venv + uv pip install -e '.[dev,viz]'"]
        Code["Edit code in src/stt_benchmark/"]
        Test["Run pytest"]
        Lint["Run ruff check"]
        Format["Run ruff format"]
        Type["Run mypy"]
    end
    
    subgraph "Code Quality Gates"
        RuffCheck["ruff check src/ tests/"]
        RuffFormat["ruff format src/ tests/"]
        MypyCheck["mypy src/"]
        PytestRun["pytest tests/"]
    end
    
    subgraph "Git Workflow"
        Branch["Create feature branch"]
        Commit["Commit changes"]
        Push["Push to GitHub"]
        PR["Open Pull Request"]
    end
    
    Clone --> Setup
    Setup --> Code
    Code --> Test
    Test --> Lint
    Lint --> Format
    Format --> Type
    
    Test --> PytestRun
    Lint --> RuffCheck
    Format --> RuffFormat
    Type --> MypyCheck
    
    Type --> Branch
    Branch --> Commit
    Commit --> Push
    Push --> PR
    
    PR -.->|"CI runs tests"| PytestRun
    PR -.->|"CI checks linting"| RuffCheck
    PR -.->|"CI checks types"| MypyCheck
```

**Development Workflow: Local Testing to Pull Request**

The typical development workflow follows these steps:

1. **Make Changes**: Edit code in `src/stt_benchmark/` directory
2. **Run Tests**: Execute `pytest` to verify functionality
3. **Check Code Quality**: Run `ruff check` for linting issues
4. **Format Code**: Run `ruff format` to auto-format
5. **Type Check**: Run `mypy` to verify type annotations
6. **Commit**: Create feature branch and commit changes
7. **Pull Request**: Push to GitHub and open PR (CI runs all checks)

Sources: [pyproject.toml:51-56](), [pyproject.toml:71-98]()

---

## Code Quality Tools

The project uses three main code quality tools configured in [pyproject.toml:71-98]():

### Ruff (Linting & Formatting)

Ruff is a fast Python linter and formatter that replaces multiple tools (flake8, isort, pyupgrade, etc.).

**Configuration** ([pyproject.toml:71-88]()):
- Target version: Python 3.10
- Line length: 100 characters
- Enabled rules: pycodestyle, pyflakes, isort, flake8-bugbear, comprehensions, pyupgrade
- Ignored: E501 (line too long), B008 (function calls in defaults)

**Usage:**

```bash
# Check for linting issues
ruff check src/ tests/

# Auto-fix issues
ruff check --fix src/ tests/

# Format code
ruff format src/ tests/

# Check formatting without applying
ruff format --check src/ tests/
```

### Mypy (Type Checking)

Mypy performs static type checking to catch type errors before runtime.

**Configuration** ([pyproject.toml:90-94]()):
- Python version: 3.10
- Warns on unused configs and return type issues
- Source path: `src/`

**Usage:**

```bash
# Type check source code
mypy src/

# Type check specific module
mypy src/stt_benchmark/cli/
```

### Pytest (Testing)

Pytest is used for unit and integration testing with async support.

**Configuration** ([pyproject.toml:96-98]()):
- Async mode: auto (supports asyncio tests)
- Test paths: `tests/` directory

**Usage:**

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_storage.py

# Run tests matching pattern
pytest -k "test_database"

# Show print statements
pytest -s
```

Sources: [pyproject.toml:71-98]()

---

## Testing Strategy

```mermaid
graph TB
    subgraph "Test Database Isolation"
        ProdDB["results.db<br/>(Production)"]
        TestDB["test_results.db<br/>(Test environment)"]
    end
    
    subgraph "Test Execution"
        PytestRunner["pytest runner"]
        TestFiles["tests/*.py"]
        Fixtures["@pytest.fixture"]
    end
    
    subgraph "CLI Testing"
        TestFlag["CLI commands with --test flag"]
        MockServices["Mock STT services"]
        TempAudio["Temporary audio files"]
    end
    
    TestFiles --> PytestRunner
    Fixtures --> PytestRunner
    
    PytestRunner --> TestDB
    PytestRunner --> TempAudio
    PytestRunner --> MockServices
    
    TestFlag --> TestDB
    
    ProdDB -.->|"Never modified by tests"| PytestRunner
    
    TestDB -.->|"Cleaned up after tests"| PytestRunner
```

**Test Database Isolation Strategy**

The STT Benchmark uses a dual-database architecture for testing:

- **Production Database**: `stt_benchmark_data/results.db` - never modified by tests
- **Test Database**: `stt_benchmark_data/test_results.db` - isolated test environment

Tests use the `--test` flag when invoking CLI commands to ensure they write to the test database. This prevents test runs from corrupting production benchmark data. See [Test vs Production Databases](#6.3) for more details on this isolation strategy.

**Running Tests:**

```bash
# Run all tests with async support
pytest

# Run with coverage report
pytest --cov=stt_benchmark --cov-report=html

# Run only unit tests (fast)
pytest tests/unit/

# Run only integration tests (slower)
pytest tests/integration/
```

Sources: [pyproject.toml:51-53](), [pyproject.toml:96-98]()

---

## Project Structure

The project follows a standard Python package layout with source code under `src/`:

```mermaid
graph TB
    subgraph "src/stt_benchmark/"
        Init["__init__.py<br/>(Package version)"]
        
        subgraph "cli/"
            Main["main.py<br/>(Typer app entry point)"]
            Download["download.py"]
            Run["run.py"]
            GroundTruth["ground_truth.py"]
            WER["wer.py"]
            Report["report.py"]
            Export["export.py"]
        end
        
        subgraph "analysis/"
            Stats["statistics.py<br/>(WER/TTFS aggregation)"]
            SemanticWER["semantic_wer.py<br/>(Claude evaluation)"]
            Plots["plots.py<br/>(Matplotlib charts)"]
        end
        
        subgraph "storage/"
            Database["database.py<br/>(SQLite abstraction)"]
            Models["models.py<br/>(Pydantic models)"]
        end
        
        subgraph "benchmarking/"
            Runner["runner.py<br/>(BenchmarkRunner)"]
            Observers["observers.py<br/>(Metrics collection)"]
        end
        
        subgraph "ground_truth/"
            Gemini["gemini.py<br/>(GeminiTranscriber)"]
            Interactive["interactive_review.py"]
        end
        
        subgraph "dataset/"
            Downloader["downloader.py<br/>(DatasetDownloader)"]
            Creator["create_hf_dataset.py"]
        end
        
        Config["config.py<br/>(Settings management)"]
    end
    
    subgraph "Entry Points"
        CLIEntry["stt-benchmark command"]
        PipInstall["pip install -e ."]
    end
    
    PipInstall --> Init
    CLIEntry --> Main
    
    Main --> Download
    Main --> Run
    Main --> GroundTruth
    Main --> WER
    Main --> Report
    Main --> Export
    
    Run --> Runner
    Runner --> Observers
    
    GroundTruth --> Gemini
    GroundTruth --> Interactive
    
    WER --> SemanticWER
    
    Report --> Stats
    Report --> Plots
    
    Download --> Downloader
    
    Database --> Models
```

**Module Responsibilities Mapping**

This diagram maps high-level system concepts to their actual code locations:

| System Concept | Code Location | Key Classes/Functions |
|----------------|---------------|----------------------|
| CLI Commands | `src/stt_benchmark/cli/*.py` | Typer app, command handlers |
| Database Layer | `src/stt_benchmark/storage/` | `Database`, `SampleModel`, `BenchmarkResultModel` |
| TTFS Measurement | `src/stt_benchmark/benchmarking/` | `BenchmarkRunner`, `MetricsCollector` |
| Ground Truth Generation | `src/stt_benchmark/ground_truth/` | `GeminiTranscriber`, `interactive_review` |
| Semantic WER | `src/stt_benchmark/analysis/semantic_wer.py` | `SemanticWERCalculator` |
| Statistics & Reporting | `src/stt_benchmark/analysis/` | `generate_service_comparison`, `create_pareto_plot` |
| Configuration | `src/stt_benchmark/config.py` | `get_config()`, settings management |
| Dataset Management | `src/stt_benchmark/dataset/` | `DatasetDownloader`, `create_hf_dataset.py` |

The package structure is defined in [pyproject.toml:68-69]() with `packages = ["src/stt_benchmark"]`. For detailed module responsibilities, see [Package Structure](#10.4).

Sources: [pyproject.toml:68-69](), [src/stt_benchmark/__init__.py:1-4]()

---

## Directory Structure and Git Ignore

The project maintains the following directory structure:

```mermaid
graph TB
    subgraph "Version Controlled"
        Src["src/stt_benchmark/<br/>(Python package)"]
        Tests["tests/<br/>(Test suite)"]
        PyProject["pyproject.toml<br/>(Package config)"]
        README["README.md"]
        GitIgnore[".gitignore"]
    end
    
    subgraph "Ignored by Git (.gitignore)"
        VEnv[".venv/<br/>(Virtual environment)"]
        Cache["__pycache__/<br/>(Python bytecode)"]
        Dist["dist/, build/<br/>(Package builds)"]
        DataDir["stt_benchmark_data/<br/>(Audio & databases)"]
        EnvFile[".env<br/>(API keys)"]
        Credentials["credentials.json<br/>(Google service account)"]
        IDE[".vscode/, .idea/<br/>(IDE settings)"]
    end
    
    GitIgnore -.->|"Excludes"| VEnv
    GitIgnore -.->|"Excludes"| Cache
    GitIgnore -.->|"Excludes"| Dist
    GitIgnore -.->|"Excludes"| DataDir
    GitIgnore -.->|"Excludes"| EnvFile
    GitIgnore -.->|"Excludes"| Credentials
    GitIgnore -.->|"Excludes"| IDE
```

**Important Ignored Patterns** ([.gitignore]()):

| Pattern | Lines | Purpose |
|---------|-------|---------|
| `.venv`, `venv/`, `env/` | 5-6 | Virtual environments |
| `__pycache__/`, `*.pyc` | 3 | Python bytecode cache |
| `.env` | 30 | API keys and secrets |
| `stt_benchmark_data/` | 53 | Audio files, databases, results |
| `credentials.json` | 54 | Google service account credentials |
| `dist/`, `build/`, `*.egg-info/` | 12-28 | Package distribution artifacts |
| `.DS_Store` | 29, 47 | macOS metadata |
| `.vscode/`, `.idea/` | 1, 7 | IDE configuration |

**Critical Security Note**: The `.env` file and `credentials.json` are excluded from version control to prevent accidental exposure of API keys. Never commit these files. See [Service Configuration](#2.2) for setting up credentials.

Sources: [.gitignore:1-54]()

---

## Contributing Guidelines

### Development Cycle

1. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**
   - Edit code in `src/stt_benchmark/`
   - Add tests in `tests/` for new functionality
   - Update documentation if needed

3. **Run Code Quality Checks**
   ```bash
   # Run all checks in sequence
   ruff check src/ tests/
   ruff format src/ tests/
   mypy src/
   pytest
   ```

4. **Commit with Descriptive Messages**
   ```bash
   git add .
   git commit -m "feat: add support for new STT provider"
   ```

5. **Push and Create Pull Request**
   ```bash
   git push origin feature/your-feature-name
   ```

### Code Style Requirements

All contributions must pass:
- ✅ Ruff linting (no errors or warnings)
- ✅ Ruff formatting (code auto-formatted)
- ✅ Mypy type checking (no type errors)
- ✅ Pytest test suite (all tests passing)

### Adding New Dependencies

When adding new dependencies, update [pyproject.toml:22-59]():

```bash
# Add to appropriate section
# Core dependency
# [project.dependencies]
# "new-package>=1.0.0"

# Dev dependency
# [project.optional-dependencies.dev]
# "new-dev-tool>=1.0.0"

# Reinstall after updating
uv pip install -e ".[dev,viz]"
```

### Testing Requirements

- All new features must include tests
- Tests should use the `--test` flag to avoid modifying production data
- Async code should use `pytest-asyncio` fixtures
- Aim for high test coverage of critical paths

Sources: [pyproject.toml:22-59](), [pyproject.toml:71-98]()

---

## Build and Distribution

The project uses `hatchling` as the build backend ([pyproject.toml:64-66]()):

```bash
# Build package for distribution
uv build

# Install built package
pip install dist/stt_benchmark-0.1.0-py3-none-any.whl

# Publish to PyPI (maintainers only)
uv publish
```

The package configuration in [pyproject.toml:68-69]() specifies that the built wheel should include the `src/stt_benchmark` package.

Sources: [pyproject.toml:64-69]()

---

## Environment Variables for Development

During development, you may need to set up environment variables for testing API integrations:

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `GOOGLE_API_KEY` | Google Gemini API | Ground truth generation |
| `ANTHROPIC_API_KEY` | Claude API | Semantic WER evaluation |
| `DEEPGRAM_API_KEY`, etc. | STT service APIs | Running benchmarks |

Create a `.env` file in the project root (automatically ignored by git):

```bash
# .env file
GOOGLE_API_KEY=your_gemini_key
ANTHROPIC_API_KEY=your_claude_key
DEEPGRAM_API_KEY=your_deepgram_key
# ... other service keys
```

For complete service configuration details, see [Service Configuration](#2.2).

Sources: [.gitignore:30]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/stt_benchmark/__init__.py](src/stt_benchmark/__init__.py)
- [src/stt_benchmark/analysis/__init__.py](src/stt_benchmark/analysis/__init__.py)
- [src/stt_benchmark/cli/__init__.py](src/stt_benchmark/cli/__init__.py)

</details>



This page documents the organization of the `stt-benchmark` Python package, explaining the purpose of each module and how they relate to each other. For architectural patterns and component interactions, see [System Architecture](#10.2). For development environment setup, see [Development Setup](#10.3).

---

## Overview

The `stt-benchmark` package is organized into four primary modules that reflect the system's architecture:

| Module | Purpose | Primary Responsibilities |
|--------|---------|-------------------------|
| `cli/` | Command-line interface | Argument parsing, command routing, user interaction |
| `analysis/` | Statistical analysis | WER computation, statistics aggregation, report generation, visualization |
| `storage/` | Data persistence | Database abstraction, schema management, query interface |
| Root module | Core operations | Dataset downloading, benchmark execution, ground truth generation |

This modular structure enforces separation of concerns: CLI code handles user interaction, core modules implement business logic, storage modules abstract database operations, and analysis modules process results.

**Sources:** [src/stt_benchmark/__init__.py:1-4](), [src/stt_benchmark/cli/__init__.py:1-2](), [src/stt_benchmark/analysis/__init__.py:1-6]()

---

## Package Layout

```mermaid
graph TB
    subgraph "stt_benchmark/"
        Init["__init__.py<br/>Package version"]
        
        subgraph "cli/"
            CLIInit["__init__.py"]
            Main["main.py<br/>CLI entry point"]
            Download["download.py<br/>download command"]
            Run["run.py<br/>run command"]
            GroundTruth["ground_truth.py<br/>ground-truth command"]
            WER["wer.py<br/>wer command"]
            Report["report.py<br/>report command"]
            Export["export.py<br/>export command"]
        end
        
        subgraph "analysis/"
            AnalysisInit["__init__.py<br/>compute_statistics export"]
            Statistics["statistics.py<br/>compute_statistics()"]
            SemanticWER["semantic_wer.py<br/>SemanticWERCalculator"]
            Plotting["plotting.py<br/>plot_pareto_frontier()"]
        end
        
        subgraph "storage/"
            StorageInit["__init__.py"]
            Database["database.py<br/>Database class"]
            Schema["schema.py<br/>Table definitions"]
        end
        
        subgraph "Core modules (root)"
            DatasetDownloader["dataset_downloader.py<br/>DatasetDownloader class"]
            BenchmarkRunner["benchmark_runner.py<br/>BenchmarkRunner class"]
            GeminiTranscriber["gemini_transcriber.py<br/>GeminiTranscriber class"]
            Config["config.py<br/>get_config()"]
            Constants["constants.py<br/>System constants"]
        end
    end
    
    Main --> Download
    Main --> Run
    Main --> GroundTruth
    Main --> WER
    Main --> Report
    Main --> Export
    
    Download --> DatasetDownloader
    Run --> BenchmarkRunner
    GroundTruth --> GeminiTranscriber
    WER --> SemanticWER
    Report --> Statistics
    Report --> Plotting
    
    BenchmarkRunner --> Database
    GeminiTranscriber --> Database
    SemanticWER --> Database
    Statistics --> Database
    
    Database --> Schema
    
    DatasetDownloader --> Config
    BenchmarkRunner --> Config
    GeminiTranscriber --> Config
    SemanticWER --> Config
```

**Diagram: Package Module Organization and Dependencies**

This diagram shows the hierarchical structure of the package and the primary dependency flow. CLI command modules delegate to core operation classes, which interact with the database through the storage layer abstraction.

**Sources:** [src/stt_benchmark/__init__.py:1-4](), [src/stt_benchmark/cli/__init__.py:1-2](), [src/stt_benchmark/analysis/__init__.py:1-6]()

---

## CLI Module (`cli/`)

The CLI module contains all command implementations accessible through the `stt-benchmark` command.

### Module Structure

| File | Primary Classes/Functions | Purpose |
|------|-------------------------|---------|
| `main.py` | `main()`, argument parser setup | Entry point, command routing |
| `download.py` | `download_command()` | Implements `download` command |
| `run.py` | `run_command()` | Implements `run` command |
| `ground_truth.py` | `ground_truth_command()`, `iterate_command()`, `review_command()`, `import_command()`, `edit_command()`, `list_runs_command()` | Implements all `ground-truth` subcommands |
| `wer.py` | `wer_command()` | Implements `wer` command |
| `report.py` | `report_command()` | Implements `report` command |
| `export.py` | `export_command()` | Implements `export` command |

### Design Pattern

Each command module follows a consistent pattern:
1. Define command-specific arguments using `argparse`
2. Implement a `{command}_command()` function that accepts parsed arguments
3. Instantiate required core classes (e.g., `BenchmarkRunner`, `GeminiTranscriber`)
4. Delegate business logic to core classes
5. Present results to the user through console output

This separation ensures CLI concerns (argument parsing, output formatting) remain decoupled from business logic (benchmarking, transcription).

**Sources:** [src/stt_benchmark/cli/__init__.py:1-2]()

---

## Analysis Module (`analysis/`)

The analysis module processes benchmark results to produce statistical summaries, WER calculations, and visualizations.

### Module Structure

```mermaid
graph LR
    subgraph "analysis/"
        Init["__init__.py<br/>exports compute_statistics"]
        Stats["statistics.py"]
        SemWER["semantic_wer.py"]
        Plot["plotting.py"]
    end
    
    subgraph "Key Classes"
        ComputeStats["compute_statistics()<br/>Aggregates TTFS and WER"]
        SemanticWERCalc["SemanticWERCalculator<br/>Claude-based evaluation"]
        PlotPareto["plot_pareto_frontier()<br/>Matplotlib visualization"]
    end
    
    Stats --> ComputeStats
    SemWER --> SemanticWERCalc
    Plot --> PlotPareto
    
    Init --> ComputeStats
```

**Diagram: Analysis Module Components**

### Key Components

| Component | Responsibilities |
|-----------|-----------------|
| `statistics.py::compute_statistics()` | Aggregates benchmark results by service, computes TTFS percentiles (median, P95, P99), pools WER metrics across samples, breaks down statistics by duration buckets |
| `semantic_wer.py::SemanticWERCalculator` | Performs semantic WER evaluation using Claude API, normalizes reference and hypothesis texts, stores reasoning traces for debugging |
| `plotting.py::plot_pareto_frontier()` | Generates Pareto frontier plots showing latency vs accuracy trade-offs, supports custom plot configuration via `plot-config.json` |

### Public API

The analysis module exports `compute_statistics` as its primary public function:

[src/stt_benchmark/analysis/__init__.py:3-5]()

This function is called by the `report` command to generate statistical summaries.

**Sources:** [src/stt_benchmark/analysis/__init__.py:1-6]()

---

## Storage Module (`storage/`)

The storage module provides database abstraction, ensuring all database interactions go through a consistent interface.

### Module Structure

| File | Purpose | Key Classes |
|------|---------|-------------|
| `database.py` | Database connection management, query methods | `Database` class |
| `schema.py` | Table definitions, schema creation | Table schema constants |

### Database Abstraction Pattern

The `Database` class provides:
- **Connection management**: Handles `results.db` and `test_results.db` separation
- **Query interface**: Methods for inserting and querying samples, benchmark results, ground truths, WER metrics
- **Transaction support**: Ensures atomic operations for batch inserts
- **Schema initialization**: Creates tables on first use

### Key Methods

```mermaid
graph TB
    subgraph "Database Class Methods"
        direction TB
        
        Connect["__init__(db_path)<br/>Initialize connection"]
        
        Samples["insert_sample()<br/>get_samples()<br/>get_sample_by_id()"]
        
        Benchmark["insert_benchmark_result()<br/>get_benchmark_results()<br/>get_benchmark_stats()"]
        
        GT["insert_ground_truth()<br/>update_ground_truth()<br/>get_ground_truths()"]
        
        WERMethods["insert_wer_metric()<br/>get_wer_metrics()<br/>force_recalculate_wer()"]
        
        Traces["insert_semantic_trace()<br/>get_semantic_traces()"]
    end
    
    Connect --> Samples
    Connect --> Benchmark
    Connect --> GT
    Connect --> WERMethods
    Connect --> Traces
```

**Diagram: Database Class Method Categories**

This abstraction enables test/production database separation (see [Test vs Production Databases](#6.3)) by simply passing different `db_path` values.

**Sources:** Inferred from system architecture

---

## Core Modules (Root Package)

Core operational classes reside in the root `stt_benchmark/` package rather than in submodules.

### Module Structure

```mermaid
graph TB
    subgraph "Core Operation Classes"
        DD["dataset_downloader.py<br/>DatasetDownloader"]
        BR["benchmark_runner.py<br/>BenchmarkRunner"]
        GT["gemini_transcriber.py<br/>GeminiTranscriber"]
    end
    
    subgraph "Configuration & Constants"
        Cfg["config.py<br/>get_config()"]
        Const["constants.py<br/>SAMPLE_RATE<br/>VAD_STOP_SECS<br/>DEFAULT_SAMPLES"]
    end
    
    subgraph "External Dependencies"
        HF["HuggingFace datasets API"]
        Pipecat["pipecat-ai framework"]
        Gemini["Google Gemini API"]
    end
    
    DD --> HF
    DD --> Cfg
    
    BR --> Pipecat
    BR --> Cfg
    BR --> Const
    
    GT --> Gemini
    GT --> Cfg
```

**Diagram: Core Module Dependencies**

### Key Classes

| Class | File | Primary Responsibilities |
|-------|------|------------------------|
| `DatasetDownloader` | `dataset_downloader.py` | Downloads audio samples from HuggingFace datasets, converts to 16kHz PCM format, registers samples in database |
| `BenchmarkRunner` | `benchmark_runner.py` | Orchestrates Pipecat pipeline for STT benchmarking, measures TTFS using VAD and metrics collector, stores results |
| `GeminiTranscriber` | `gemini_transcriber.py` | Generates ground truth transcriptions using Gemini API, supports both direct database saves and JSONL iteration files |

### Configuration System

The `config.py` module provides centralized configuration through `get_config()`:

- Loads environment variables from `.env` file
- Validates required API keys
- Provides defaults for system parameters (sample rate, VAD settings, database paths)
- Returns a configuration object used throughout the application

**Sources:** Inferred from system architecture and CLI diagrams

---

## Module Interaction Patterns

### Data Flow Across Modules

```mermaid
graph TB
    subgraph "CLI Layer"
        DownloadCmd["download.py<br/>download_command()"]
        RunCmd["run.py<br/>run_command()"]
        WERCmd["wer.py<br/>wer_command()"]
        ReportCmd["report.py<br/>report_command()"]
    end
    
    subgraph "Business Logic Layer"
        DDClass["DatasetDownloader"]
        BRClass["BenchmarkRunner"]
        WERClass["SemanticWERCalculator"]
        StatsFunc["compute_statistics()"]
    end
    
    subgraph "Data Layer"
        DB["Database"]
        FS["File System<br/>stt_benchmark_data/"]
    end
    
    DownloadCmd --> DDClass
    RunCmd --> BRClass
    WERCmd --> WERClass
    ReportCmd --> StatsFunc
    
    DDClass --> DB
    DDClass --> FS
    
    BRClass --> DB
    BRClass --> FS
    
    WERClass --> DB
    
    StatsFunc --> DB
```

**Diagram: Three-Tier Module Interaction Pattern**

The package follows a three-tier architecture:

1. **CLI Layer**: User-facing commands that parse arguments and format output
2. **Business Logic Layer**: Core classes that implement domain operations
3. **Data Layer**: Database and file system abstractions for persistence

This layering ensures:
- Business logic can be reused outside the CLI context
- Database implementation can be changed without affecting business logic
- Tests can mock the data layer to verify business logic in isolation

**Sources:** Inferred from overall system architecture

---

## Import Conventions

### Public API Exports

Modules use `__init__.py` to control their public API:

[src/stt_benchmark/__init__.py:1-4]() - Package version only  
[src/stt_benchmark/analysis/__init__.py:3-5]() - Exports `compute_statistics`  
[src/stt_benchmark/cli/__init__.py:1-2]() - No exports (commands accessed through `main.py`)

### Internal Imports

Internal modules import from each other using absolute imports:

```python
from stt_benchmark.storage.database import Database
from stt_benchmark.analysis.statistics import compute_statistics
from stt_benchmark.config import get_config
```

This convention ensures:
- Clear dependency relationships
- No circular import issues
- Easy to refactor and move modules

**Sources:** [src/stt_benchmark/__init__.py:1-4](), [src/stt_benchmark/analysis/__init__.py:1-6](), [src/stt_benchmark/cli/__init__.py:1-2]()

---

## Extension Points

The modular structure provides clear extension points for adding functionality:

| Extension Scenario | Module to Modify | Approach |
|-------------------|------------------|----------|
| Add new CLI command | `cli/` | Create new command module, register in `main.py` |
| Add new STT service | `benchmark_runner.py` | Add service configuration, pipecat-ai handles API differences |
| Add new analysis metric | `analysis/statistics.py` | Extend `compute_statistics()` to calculate new metric |
| Add new visualization | `analysis/plotting.py` | Create new plotting function following `plot_pareto_frontier()` pattern |
| Change database backend | `storage/database.py` | Implement new `Database` class with same interface |

This extensibility is demonstrated by the system's support for 20+ STT services without per-service code in the benchmark runner (achieved through pipecat-ai abstraction).

**Sources:** Inferred from system architecture and design patterns

---

# Page: Troubleshooting & FAQ

# Troubleshooting & FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/analysis.md](docs/analysis.md)
- [docs/cli.md](docs/cli.md)

</details>



This page provides solutions to common errors, configuration issues, and workflow problems encountered when using the STT Benchmark system. For general usage instructions, see [Quick Start Guide](#2.3). For complete command documentation, see [CLI Commands Reference](#3).

---

## Common Error Messages and Solutions

### Download Command Errors

#### Error: "Failed to download dataset from HuggingFace"

**Symptoms:**
```
Error: Failed to download dataset from HuggingFace
ConnectionError: Unable to connect to huggingface.co
```

**Solutions:**

| Cause | Solution |
|-------|----------|
| Network connectivity | Check internet connection and firewall settings |
| HuggingFace outage | Verify https://status.huggingface.co/ |
| Credentials required | Set `HF_TOKEN` in `.env` if accessing private datasets |
| Proxy configuration | Set `http_proxy` and `https_proxy` environment variables |

**Quick fix:**
```bash
# Test connectivity
curl -I https://huggingface.co

# Retry download with verbose logging
uv run stt-benchmark download --num-samples 10
```

**Sources:** [README.md:58-76](), [docs/cli.md:24-53]()

---

#### Error: "Invalid duration range"

**Symptoms:**
```
Error: min_duration (15.0) must be less than max_duration (10.0)
```

**Solution:**
```bash
# Correct: min < max
uv run stt-benchmark download --min-duration 5 --max-duration 15

# Wrong: min > max
uv run stt-benchmark download --min-duration 15 --max-duration 10  # ERROR
```

**Sources:** [docs/cli.md:34-41]()

---

### Run Command Errors

#### Error: "API key not set for service"

**Symptoms:**
```
Error: DEEPGRAM_API_KEY not set
Cannot initialize service: deepgram
```

**Diagnostic flowchart:**

```mermaid
graph TB
    Error["API key not set error"]
    CheckEnv["Check .env file exists"]
    EnvExists{".env exists?"}
    CreateEnv["Copy env.example to .env"]
    CheckKey["Check key in .env"]
    KeyExists{"Key present?"}
    AddKey["Add API key to .env"]
    CheckFormat["Check key format"]
    FormatOK{"Correct format?"}
    FixFormat["Fix: DEEPGRAM_API_KEY=sk-..."]
    CheckService["Verify service name"]
    ServiceMatch{"Name matches?"}
    FixService["Fix service name typo"]
    Success["Test with --test --limit 1"]
    
    Error --> CheckEnv
    CheckEnv --> EnvExists
    EnvExists -->|No| CreateEnv
    EnvExists -->|Yes| CheckKey
    CreateEnv --> CheckKey
    CheckKey --> KeyExists
    KeyExists -->|No| AddKey
    KeyExists -->|Yes| CheckFormat
    AddKey --> CheckFormat
    CheckFormat --> FormatOK
    FormatOK -->|No| FixFormat
    FormatOK -->|Yes| CheckService
    FixFormat --> CheckService
    CheckService --> ServiceMatch
    ServiceMatch -->|No| FixService
    ServiceMatch -->|Yes| Success
    FixService --> Success
```

**Step-by-step solution:**

```bash
# 1. Verify .env file exists
ls -la .env
# If not, copy template:
cp env.example .env

# 2. Check if key is set
grep DEEPGRAM_API_KEY .env

# 3. Verify format (no quotes, no spaces)
# Correct:   DEEPGRAM_API_KEY=abc123def456
# Wrong:     DEEPGRAM_API_KEY="abc123def456"
# Wrong:     DEEPGRAM_API_KEY = abc123def456

# 4. Test service configuration
uv run stt-benchmark run --test --services deepgram --limit 1 --no-skip-existing
```

**Sources:** [README.md:89-94](), [docs/cli.md:505-513]()

---

#### Error: "No samples found to benchmark"

**Symptoms:**
```
No samples found to benchmark
Database query returned 0 rows
```

**Solution mapping:**

| Scenario | Command to Run |
|----------|---------------|
| Never downloaded samples | `uv run stt-benchmark download --num-samples 100` |
| Using `--test` but no samples in test DB | Download creates samples in main DB only. The test DB automatically copies sample references when you first run `--test` |
| All samples already benchmarked | Use `--no-skip-existing` to re-run |
| Database corruption | Delete `stt_benchmark_data/results.db` and re-download |

```bash
# Verify samples exist in database
sqlite3 stt_benchmark_data/results.db "SELECT COUNT(*) FROM samples;"

# Check which samples are missing benchmark results
sqlite3 stt_benchmark_data/results.db "
SELECT COUNT(*) as unbenchmarked_samples 
FROM samples s 
WHERE NOT EXISTS (
  SELECT 1 FROM benchmark_results br 
  WHERE br.sample_id = s.id 
  AND br.service_name = 'deepgram'
);"
```

**Sources:** [docs/cli.md:66-110](), [docs/analysis.md:33-50]()

---

#### Error: "Service configuration failed"

**Symptoms:**
```
Error initializing service 'deepgram': Invalid model parameter
AttributeError: 'DeepgramSTTService' object has no attribute 'model'
```

**Troubleshooting decision tree:**

```mermaid
graph TB
    ServiceError["Service configuration failed"]
    CheckVersion["Check Pipecat version"]
    VersionOK{"Version >= 0.0.102?"}
    Upgrade["uv sync --upgrade"]
    CheckModel["Check --model parameter"]
    ModelValid{"Model supported?"}
    RemoveModel["Remove --model or use valid value"]
    CheckCode["Check services.py factory"]
    CodeOK{"Factory correct?"}
    FixCode["Fix service initialization"]
    TestService["Test with: --test --limit 1"]
    
    ServiceError --> CheckVersion
    CheckVersion --> VersionOK
    VersionOK -->|No| Upgrade
    VersionOK -->|Yes| CheckModel
    Upgrade --> CheckModel
    CheckModel --> ModelValid
    ModelValid -->|No| RemoveModel
    ModelValid -->|Yes| CheckCode
    RemoveModel --> TestService
    CheckCode --> CodeOK
    CodeOK -->|No| FixCode
    CodeOK -->|Yes| TestService
    FixCode --> TestService
```

**Solutions:**

```bash
# 1. Check Pipecat version
uv run python -c "import pipecat; print(pipecat.__version__)"

# 2. Upgrade dependencies
uv sync --upgrade

# 3. Test service without custom model
uv run stt-benchmark run --test --services deepgram --limit 1

# 4. Test with specific model (if supported)
uv run stt-benchmark run --test --services deepgram --model nova-2 --limit 1
```

**Sources:** [docs/cli.md:96-110](), [docs/cli.md:532-577]()

---

### Ground Truth Command Errors

#### Error: "No samples found for ground truth generation"

**Symptoms:**
```
No samples found for ground truth generation
0 samples need transcription
```

**Root causes and fixes:**

| Cause | Check | Fix |
|-------|-------|-----|
| No samples downloaded | `sqlite3 stt_benchmark_data/results.db "SELECT COUNT(*) FROM samples;"` | Run `download` command |
| All samples have ground truth | `sqlite3 stt_benchmark_data/results.db "SELECT COUNT(*) FROM ground_truths;"` | Use `--force` flag |
| Using wrong database | Check for `--test` flag mismatch | Match `--test` flag with original download |

**Sources:** [docs/analysis.md:105-123]()

---

#### Error: "GOOGLE_API_KEY not set"

**Symptoms:**
```
Error: GOOGLE_API_KEY environment variable not set
Cannot initialize Gemini client
```

**Solution:**
```bash
# 1. Set API key in .env
echo "GOOGLE_API_KEY=your_key_here" >> .env

# 2. Verify key is set
grep GOOGLE_API_KEY .env

# 3. Test ground truth generation
uv run stt-benchmark ground-truth --limit 5
```

**Sources:** [README.md:89-94](), [docs/cli.md:505-513]()

---

#### Error: "Import failed: File not found"

**Common mistake - importing the notes file instead of the main file:**

```mermaid
graph LR
    subgraph "ground_truth_runs directory"
        MainFile["2026-01-03_17-00-06.jsonl<br/>(AI transcriptions)"]
        NotesFile["2026-01-03_17-00-06_notes.jsonl<br/>(Your edits)"]
    end
    
    subgraph "Import Command"
        ImportCmd["ground-truth import"]
    end
    
    subgraph "Database"
        DB[("results.db<br/>ground_truths table")]
    end
    
    MainFile -->|"✓ CORRECT: Import this"| ImportCmd
    NotesFile -.->|"✗ WRONG: Not directly imported"| ImportCmd
    NotesFile -.->|"Auto-detected by import"| MainFile
    ImportCmd -->|"Merges corrections"| DB
    
    style MainFile fill:#e1ffe1
    style NotesFile fill:#ffe1e1
```

**Wrong:**
```bash
# This will fail - notes file is not importable directly
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06_notes.jsonl
```

**Correct:**
```bash
# Import the main JSONL file - notes are auto-detected
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl

# The import automatically finds and merges:
# 2026-01-03_17-00-06_notes.jsonl (if it exists)
```

**Path troubleshooting:**

```bash
# 1. List available runs
uv run stt-benchmark ground-truth list

# 2. Find the full path
ls -la stt_benchmark_data/ground_truth_runs/

# 3. Use absolute path if relative path fails
uv run stt-benchmark ground-truth import \
  "$PWD/stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl"

# 4. Verify files exist
ls -la stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06*
```

**Sources:** [docs/cli.md:173-222]()

---

#### Error: "Sample ID not found in database"

**Symptoms during import:**
```
Warning: Sample d3f4a5b2 not found in local database (skipped)
Successfully imported 87 out of 100 samples
```

**Explanation:**

The JSONL file may contain samples that aren't in your local database. This happens when:
1. You're importing someone else's ground truth run
2. You deleted samples from your database
3. You're importing to `--test` database but samples only exist in main database

**Solution:**

```bash
# 1. Import only downloads samples that exist locally
# Missing samples are automatically skipped (this is expected)

# 2. To import all samples, download them first
uv run stt-benchmark download --num-samples 1000

# 3. Then re-import
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl
```

**Sources:** [docs/cli.md:173-222]()

---

#### Error: "ffplay not found" (during review)

**Symptoms:**
```
Error: ffplay command not found
Cannot play audio during review
```

**Solutions by platform:**

| Platform | Installation Command |
|----------|---------------------|
| **macOS** | `brew install ffmpeg` |
| **Ubuntu/Debian** | `sudo apt-get install ffmpeg` |
| **Windows** | Download from https://ffmpeg.org/download.html and add to PATH |
| **Alternative** | Use `ground-truth edit <sample_id>` for text-only corrections |

**Test audio playback:**
```bash
# Verify ffplay is installed
which ffplay

# Test with a sample audio file
ffplay stt_benchmark_data/audio/sample_001.wav
```

**Sources:** [docs/cli.md:242-289]()

---

### WER Command Errors

#### Error: "ANTHROPIC_API_KEY not set"

**Symptoms:**
```
Error: ANTHROPIC_API_KEY environment variable not set
Cannot initialize Claude client for semantic WER
```

**Solution:**
```bash
# 1. Add to .env
echo "ANTHROPIC_API_KEY=sk-ant-..." >> .env

# 2. Verify
grep ANTHROPIC_API_KEY .env

# 3. Test WER calculation
uv run stt-benchmark wer --services deepgram --limit 5
```

**Sources:** [README.md:89-94](), [docs/cli.md:505-513]()

---

#### Error: "No ground truth found for sample"

**Most common issue - test database missing ground truth:**

```mermaid
graph TB
    subgraph "Main Database (results.db)"
        MainSamples["samples table<br/>(downloaded)"]
        MainGT["ground_truths table<br/>(populated)"]
    end
    
    subgraph "Test Database (test_results.db)"
        TestSamples["samples table<br/>(auto-copied from main)"]
        TestGT["ground_truths table<br/>(EMPTY!)"]
    end
    
    subgraph "Commands"
        Download["download"]
        RunTest["run --test"]
        WERTest["wer --test"]
    end
    
    Download -->|"Creates"| MainSamples
    Download -->|"May create"| MainGT
    RunTest -->|"Copies references"| TestSamples
    RunTest -.->|"Does NOT copy"| TestGT
    WERTest -->|"Requires"| TestGT
    
    TestGT -.->|"Missing ground truth!"| Error["Error: No ground truth<br/>for sample xyz"]
    
    style TestGT fill:#ffe1e1
    style Error fill:#ffe1e1
```

**Diagnosis:**

```bash
# Check if running on test database
uv run stt-benchmark wer --test  # Using --test flag?

# Count ground truth in test database
sqlite3 stt_benchmark_data/test_results.db "SELECT COUNT(*) FROM ground_truths;"
# Returns 0? That's the problem!

# Count ground truth in main database
sqlite3 stt_benchmark_data/results.db "SELECT COUNT(*) FROM ground_truths;"
```

**Solutions:**

| Scenario | Solution |
|----------|----------|
| Testing with `--test` flag | Import ground truth to test DB: `uv run stt-benchmark ground-truth import <file> --test` |
| Main database missing ground truth | Run: `uv run stt-benchmark ground-truth` |
| Only some samples missing | Check which: `sqlite3 results.db "SELECT s.id FROM samples s LEFT JOIN ground_truths g ON s.id = g.sample_id WHERE g.sample_id IS NULL;"` |

**Sources:** [docs/cli.md:519-577](), [docs/analysis.md:269-274]()

---

#### Error: "Claude API rate limit exceeded"

**Symptoms:**
```
anthropic.RateLimitError: rate_limit_error
Error 429: Too many requests
```

**Solutions:**

```bash
# 1. Wait and retry
sleep 60
uv run stt-benchmark wer --services deepgram

# 2. Process in smaller batches
uv run stt-benchmark wer --services deepgram
# (Already handles existing results automatically)

# 3. Check your rate limits at:
# https://console.anthropic.com/settings/limits

# 4. Upgrade API tier if needed
```

**Note:** The WER calculation automatically skips samples that already have metrics, so re-running after a rate limit error will resume where it left off.

**Sources:** [docs/cli.md:320-367]()

---

### Report Command Errors

#### Error: "No data found for service"

**Symptoms:**
```
No benchmark results found for service: deepgram
Cannot generate report
```

**Diagnostic checklist:**

```mermaid
graph TB
    NoData["No data found for service"]
    
    CheckService["Check service name spelling"]
    ServiceOK{"Name correct?"}
    FixName["Fix typo: 'deepgram' not 'deep-gram'"]
    
    CheckBenchmark["Check if benchmarks were run"]
    BenchmarkExists{"Results exist?"}
    RunBenchmark["Run: stt-benchmark run --services deepgram"]
    
    CheckDatabase["Check if using test database"]
    DatabaseMatch{"--test flag matches?"}
    FixDatabase["Add or remove --test flag"]
    
    CheckWER["Check if WER was calculated"]
    WERExists{"WER metrics exist?"}
    RunWER["Run: stt-benchmark wer --services deepgram"]
    
    Report["Generate report successfully"]
    
    NoData --> CheckService
    CheckService --> ServiceOK
    ServiceOK -->|No| FixName
    ServiceOK -->|Yes| CheckBenchmark
    FixName --> CheckBenchmark
    
    CheckBenchmark --> BenchmarkExists
    BenchmarkExists -->|No| RunBenchmark
    BenchmarkExists -->|Yes| CheckDatabase
    RunBenchmark --> CheckDatabase
    
    CheckDatabase --> DatabaseMatch
    DatabaseMatch -->|No| FixDatabase
    DatabaseMatch -->|Yes| CheckWER
    FixDatabase --> CheckWER
    
    CheckWER --> WERExists
    WERExists -->|No| RunWER
    WERExists -->|Yes| Report
    RunWER --> Report
```

**Database queries to diagnose:**

```bash
# 1. Check available services
sqlite3 stt_benchmark_data/results.db \
  "SELECT DISTINCT service_name FROM benchmark_results;"

# 2. Check result count per service
sqlite3 stt_benchmark_data/results.db \
  "SELECT service_name, COUNT(*) FROM benchmark_results GROUP BY service_name;"

# 3. Check if WER metrics exist
sqlite3 stt_benchmark_data/results.db \
  "SELECT COUNT(*) FROM wer_metrics WHERE service_name = 'deepgram';"
```

**Sources:** [docs/cli.md:369-423](), [docs/analysis.md:157-198]()

---

## Database Troubleshooting

### Understanding Test vs Production Databases

```mermaid
graph TB
    subgraph "Filesystem"
        AudioDir["stt_benchmark_data/audio/<br/>PCM audio files<br/>(shared)"]
        GTRuns["stt_benchmark_data/ground_truth_runs/<br/>JSONL files<br/>(shared)"]
    end
    
    subgraph "Production Workflow"
        ProdDB[("results.db")]
        ProdCmd1["download"]
        ProdCmd2["run"]
        ProdCmd3["ground-truth"]
        ProdCmd4["wer"]
        ProdCmd5["report"]
        
        ProdCmd1 -->|"writes samples"| ProdDB
        ProdCmd2 -->|"writes benchmark_results"| ProdDB
        ProdCmd3 -->|"writes ground_truths"| ProdDB
        ProdCmd4 -->|"writes wer_metrics"| ProdDB
        ProdCmd5 -->|"reads all tables"| ProdDB
    end
    
    subgraph "Test Workflow"
        TestDB[("test_results.db")]
        TestCmd1["run --test"]
        TestCmd2["ground-truth import --test"]
        TestCmd3["wer --test"]
        TestCmd4["report --test"]
        
        ProdDB -.->|"auto-copy samples"| TestDB
        TestCmd1 -->|"writes benchmark_results"| TestDB
        TestCmd2 -->|"writes ground_truths"| TestDB
        TestCmd3 -->|"writes wer_metrics"| TestDB
        TestCmd4 -->|"reads all tables"| TestDB
    end
    
    AudioDir -.->|"referenced by"| ProdDB
    AudioDir -.->|"referenced by"| TestDB
    GTRuns -.->|"can import to either"| ProdDB
    GTRuns -.->|"can import to either"| TestDB
    
    style ProdDB fill:#e1ffe1
    style TestDB fill:#e1f5ff
```

**Key differences:**

| Aspect | Production (`results.db`) | Test (`test_results.db`) |
|--------|--------------------------|--------------------------|
| **Created by** | `download` command | First `--test` command |
| **Samples** | Downloaded from HuggingFace | Auto-copied from production |
| **Ground truth** | From `ground-truth` or `import` | Must import separately with `--test` |
| **Purpose** | Real benchmark data | Safe experimentation |
| **Persistence** | Permanent | Can delete anytime |

**Common confusion points:**

```bash
# ❌ WRONG: Assuming test DB has ground truth
uv run stt-benchmark run --test --limit 10
uv run stt-benchmark wer --test  # ERROR: No ground truth!

# ✓ CORRECT: Import ground truth to test DB first
uv run stt-benchmark run --test --limit 10
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/2026-01-03_17-00-06.jsonl --test
uv run stt-benchmark wer --test  # Now works!
```

**Sources:** [docs/cli.md:517-577]()

---

### Database Corruption or Inconsistency

**Symptoms:**
- Inconsistent counts between tables
- "Database is locked" errors
- Segmentation faults during queries
- Missing foreign key relationships

**Recovery procedures:**

```bash
# 1. Check database integrity
sqlite3 stt_benchmark_data/results.db "PRAGMA integrity_check;"

# 2. Backup before repairs
cp stt_benchmark_data/results.db stt_benchmark_data/results.db.backup

# 3. Vacuum database to reclaim space and fix minor issues
sqlite3 stt_benchmark_data/results.db "VACUUM;"

# 4. Check for orphaned records
sqlite3 stt_benchmark_data/results.db "
SELECT COUNT(*) FROM benchmark_results br 
WHERE NOT EXISTS (
  SELECT 1 FROM samples s WHERE s.id = br.sample_id
);"

# 5. Nuclear option: Start fresh
rm stt_benchmark_data/results.db
uv run stt-benchmark download --num-samples 100
# Re-import your ground truth from JSONL files
```

**Preventing corruption:**

```bash
# Always use transactions for manual edits
sqlite3 stt_benchmark_data/results.db <<EOF
BEGIN TRANSACTION;
-- Your SQL here
COMMIT;
EOF

# Don't edit database while commands are running
# Don't kill processes mid-transaction (use Ctrl+C gracefully)
```

**Sources:** [README.md:202-221]()

---

### Inspecting Database Contents

**Useful queries for debugging:**

```bash
# Schema inspection
sqlite3 stt_benchmark_data/results.db ".schema samples"
sqlite3 stt_benchmark_data/results.db ".schema benchmark_results"
sqlite3 stt_benchmark_data/results.db ".schema ground_truths"
sqlite3 stt_benchmark_data/results.db ".schema wer_metrics"

# Count records per table
sqlite3 stt_benchmark_data/results.db "
SELECT 
  (SELECT COUNT(*) FROM samples) as samples,
  (SELECT COUNT(*) FROM benchmark_results) as benchmarks,
  (SELECT COUNT(*) FROM ground_truths) as ground_truths,
  (SELECT COUNT(*) FROM wer_metrics) as wer_metrics;
"

# Find samples missing ground truth
sqlite3 stt_benchmark_data/results.db "
SELECT s.id, s.duration_seconds 
FROM samples s 
LEFT JOIN ground_truths g ON s.id = g.sample_id 
WHERE g.sample_id IS NULL 
LIMIT 10;
"

# Find benchmarks missing WER
sqlite3 stt_benchmark_data/results.db "
SELECT br.sample_id, br.service_name 
FROM benchmark_results br 
LEFT JOIN wer_metrics w ON br.sample_id = w.sample_id 
  AND br.service_name = w.service_name 
WHERE br.error IS NULL 
  AND w.sample_id IS NULL 
LIMIT 10;
"

# Check service coverage
sqlite3 stt_benchmark_data/results.db "
SELECT 
  s.id as sample_id,
  COUNT(DISTINCT br.service_name) as services_benchmarked,
  GROUP_CONCAT(DISTINCT br.service_name) as services
FROM samples s
LEFT JOIN benchmark_results br ON s.id = br.sample_id
GROUP BY s.id
HAVING COUNT(DISTINCT br.service_name) < 3
LIMIT 10;
"
```

**Sources:** [docs/analysis.md:305-343]()

---

## Environment and Configuration Issues

### API Key Management

**Configuration flow:**

```mermaid
graph LR
    subgraph "Configuration Sources (priority order)"
        EnvFile[".env file"]
        SystemEnv["System environment variables"]
        DefaultConfig["Default values (services.py)"]
    end
    
    subgraph "Application"
        ConfigLoader["get_config()<br/>src/stt_benchmark/config.py"]
        Services["Service Factories<br/>src/stt_benchmark/services.py"]
    end
    
    subgraph "External APIs"
        STT["STT Service APIs"]
        Gemini["Google Gemini API"]
        Claude["Anthropic Claude API"]
    end
    
    EnvFile -->|"Highest priority"| ConfigLoader
    SystemEnv -->|"Fallback"| ConfigLoader
    DefaultConfig -->|"Last resort"| ConfigLoader
    
    ConfigLoader -->|"Provides keys"| Services
    Services -->|"Initialize clients"| STT
    Services -->|"Initialize clients"| Gemini
    Services -->|"Initialize clients"| Claude
    
    style EnvFile fill:#e1ffe1
```

**Common mistakes:**

| Issue | Wrong | Correct |
|-------|-------|---------|
| Quotes around values | `DEEPGRAM_API_KEY="abc123"` | `DEEPGRAM_API_KEY=abc123` |
| Spaces around equals | `DEEPGRAM_API_KEY = abc123` | `DEEPGRAM_API_KEY=abc123` |
| Comments inline | `DEEPGRAM_API_KEY=abc123 # my key` | Use separate line for comments |
| Key name typo | `DEEPGRAM_KEY=abc123` | `DEEPGRAM_API_KEY=abc123` |
| Wrong service name | `DEEP_GRAM_API_KEY=abc123` | `DEEPGRAM_API_KEY=abc123` |

**Debugging checklist:**

```bash
# 1. Verify .env exists
ls -la .env

# 2. Check specific key (no output = not set)
grep DEEPGRAM_API_KEY .env

# 3. Check for common formatting issues
cat .env | grep -E '=\s|"\s*$|\s=' 

# 4. Test key loading programmatically
uv run python -c "
from stt_benchmark.config import get_config
config = get_config()
print('DEEPGRAM_API_KEY:', 'SET' if config.deepgram_api_key else 'NOT SET')
"

# 5. Test service initialization
uv run stt-benchmark run --test --services deepgram --limit 1 --no-skip-existing
```

**Sources:** [README.md:89-94](), [docs/cli.md:505-513]()

---

### Missing Dependencies

**Symptoms:**
```
ModuleNotFoundError: No module named 'pipecat'
ImportError: cannot import name 'DeepgramSTTService'
```

**Solutions:**

```bash
# 1. Ensure uv is installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Sync dependencies
cd stt-benchmark
uv sync

# 3. Verify installation
uv run python -c "import pipecat; print(pipecat.__version__)"

# 4. If specific service missing
uv pip install "pipecat-ai[deepgram]"

# 5. Update all dependencies
uv sync --upgrade

# 6. Clear cache and reinstall
rm -rf .venv
uv sync
```

**Sources:** [README.md:79-86]()

---

### File System and Path Issues

**Common path problems:**

```mermaid
graph TB
    subgraph "Expected Structure"
        Root["stt-benchmark/<br/>(project root)"]
        DataDir["stt_benchmark_data/"]
        AudioDir["stt_benchmark_data/audio/"]
        GTDir["stt_benchmark_data/ground_truth_runs/"]
        DB["stt_benchmark_data/results.db"]
        
        Root --> DataDir
        DataDir --> AudioDir
        DataDir --> GTDir
        DataDir --> DB
    end
    
    subgraph "Common Errors"
        WrongCWD["Running from wrong directory"]
        MissingData["stt_benchmark_data/ not found"]
        PermissionDenied["Permission denied"]
    end
    
    WrongCWD -.->|"Solution"| CDRoot["cd to project root"]
    MissingData -.->|"Solution"| RunDownload["Run download command"]
    PermissionDenied -.->|"Solution"| FixPerms["chmod -R u+rwX stt_benchmark_data/"]
    
    style WrongCWD fill:#ffe1e1
    style MissingData fill:#ffe1e1
    style PermissionDenied fill:#ffe1e1
```

**Diagnostic commands:**

```bash
# 1. Verify current directory
pwd
# Should be: /path/to/stt-benchmark

# 2. Check data directory exists
ls -la stt_benchmark_data/

# 3. Check audio files
ls -la stt_benchmark_data/audio/ | head -10

# 4. Check database
ls -lh stt_benchmark_data/results.db

# 5. Check ground truth runs
ls -la stt_benchmark_data/ground_truth_runs/

# 6. Check permissions
ls -la stt_benchmark_data/
# Should show current user as owner with read/write permissions
```

**Fixing permission issues:**

```bash
# Make directory writable
chmod -R u+rwX stt_benchmark_data/

# If owned by wrong user (requires sudo)
sudo chown -R $USER:$USER stt_benchmark_data/
```

**Sources:** [README.md:201-210]()

---

## Performance Troubleshooting

### Slow Benchmarking

**Typical benchmarking times:**

| Service | 100 samples | Dominant Factor |
|---------|-------------|----------------|
| Deepgram | 2-3 minutes | TTFS (fast STT) |
| OpenAI | 4-6 minutes | TTFS (slower STT) |
| Azure | 6-8 minutes | TTFS (slower STT) |
| All services | N × service time | Sequential execution |

**If significantly slower:**

```bash
# 1. Check network latency
ping -c 5 api.deepgram.com

# 2. Monitor in real-time
uv run stt-benchmark run --services deepgram --limit 10
# Watch progress bar speed

# 3. Check system resources
top
# Look for CPU/memory bottlenecks

# 4. Test with single sample
time uv run stt-benchmark run --services deepgram --limit 1 --no-skip-existing

# 5. Check for rate limiting (exponential backoff)
# If timing increases over time, may be hitting rate limits
```

**Optimization strategies:**

| Technique | Command | Use Case |
|-----------|---------|----------|
| Limit samples | `--limit 50` | Quick testing |
| Skip existing | `--skip-existing` (default) | Resume interrupted runs |
| Test specific service | `--services deepgram` | Isolate one service |
| Shorter audio | `download --max-duration 10` | Faster processing |

**Sources:** [docs/analysis.md:77-87]()

---

### High Memory Usage

**Symptoms:**
- System slowdown during benchmarking
- OOM (Out of Memory) errors
- Swap thrashing

**Solutions:**

```bash
# 1. Process in smaller batches
uv run stt-benchmark run --services deepgram --limit 100
# Then run again (skip-existing will resume)

# 2. Monitor memory usage
uv run python -c "
import psutil
print(f'Available RAM: {psutil.virtual_memory().available / 1024**3:.1f} GB')
"

# 3. Close other applications
# 4. Increase swap space if needed (system-dependent)
# 5. Process services sequentially instead of all at once
uv run stt-benchmark run --services deepgram
uv run stt-benchmark run --services openai
# etc.
```

**Sources:** [docs/cli.md:66-110]()

---

### WER Calculation Taking Too Long

**Expected timing:**
- ~30-60 seconds per 100 samples (with Claude API)
- Depends on API rate limits and response times

**If significantly slower:**

```bash
# 1. Check which samples are pending
sqlite3 stt_benchmark_data/results.db "
SELECT COUNT(*) as pending_wer
FROM benchmark_results br
WHERE br.error IS NULL
  AND NOT EXISTS (
    SELECT 1 FROM wer_metrics w
    WHERE w.sample_id = br.sample_id
      AND w.service_name = br.service_name
  );
"

# 2. Process in batches (automatic resume)
uv run stt-benchmark wer --services deepgram
# Press Ctrl+C if needed, re-run to resume

# 3. Check Claude API status
# https://status.anthropic.com/

# 4. Verify not hitting rate limits
# Check console output for 429 errors
```

**Sources:** [docs/analysis.md:152-153](), [docs/cli.md:320-367]()

---

## Frequently Asked Questions

### General Questions

#### Q: What's the difference between TTFS and traditional latency?

**A:** Traditional latency measures request → response time. For streaming STT, there's no discrete request. TTFS measures from when the user stops speaking (VAD detection) to when the final transcription arrives—the perceived latency in a conversation.

```mermaid
graph LR
    subgraph "Traditional Request/Response"
        Req["Request sent"]
        Resp["Response received"]
        Lat1["Latency = Response - Request"]
        
        Req -->|"Time"| Resp
        Resp --> Lat1
    end
    
    subgraph "Streaming STT (TTFS)"
        Stream["Audio streaming"]
        Stop["User stops speaking<br/>(VAD detection)"]
        Final["Final transcript received"]
        Lat2["TTFS = Final - Stop"]
        
        Stream --> Stop
        Stop -->|"Time"| Final
        Final --> Lat2
    end
    
    style Lat1 fill:#e1f5ff
    style Lat2 fill:#e1ffe1
```

**Sources:** [README.md:96-127]()

---

#### Q: Why semantic WER instead of traditional WER?

**A:** Traditional WER treats all differences equally. Semantic WER focuses on errors that matter for downstream LLM applications:

| Difference | Traditional WER | Semantic WER |
|------------|----------------|--------------|
| "don't" vs "do not" | Error (1 word) | Ignored (same meaning) |
| "3" vs "three" | Error | Ignored (same value) |
| "resume" vs "play" | Not an error (both present) | Error (meaning changed) |
| Missing punctuation | Error | Ignored (LLM doesn't care) |

**Sources:** [README.md:129-143]()

---

#### Q: How many samples do I need for meaningful results?

**A:**

| Sample Count | Statistical Validity | Use Case |
|--------------|---------------------|----------|
| 10-50 | Low | Quick testing, API validation |
| 100-200 | Medium | Initial comparison |
| 500+ | Good | Production decision-making |
| 1000+ | Excellent | Published benchmarks |

**Why:** WER has high variance. Small sample sizes can be misleading. The benchmark results use 1000 samples for reliability.

**Sources:** [docs/analysis.md:42-44](), [README.md:6-20]()

---

### Workflow Questions

#### Q: Can I re-run benchmarks without losing data?

**A:** Yes, with different behaviors:

```bash
# Default: Skip samples already benchmarked
uv run stt-benchmark run --services deepgram
# Only processes new samples

# Force re-benchmark everything
uv run stt-benchmark run --services deepgram --no-skip-existing
# Re-processes all samples (overwrites results)

# Safe testing without affecting production
uv run stt-benchmark run --test --services deepgram
# Uses separate test database
```

**Sources:** [docs/cli.md:72-73](), [docs/cli.md:99-100]()

---

#### Q: How do I add new samples to an existing benchmark?

**A:**

```bash
# 1. Download additional samples with offset
uv run stt-benchmark download --num-samples 100 --offset 1000
# Skips first 1000, downloads next 100

# 2. Run benchmarks (skip-existing is automatic)
uv run stt-benchmark run --services all

# 3. Generate ground truth for new samples only
uv run stt-benchmark ground-truth
# Only processes samples without ground truth

# 4. Calculate WER for new samples
uv run stt-benchmark wer
# Only processes samples without WER metrics

# 5. View updated report
uv run stt-benchmark report
```

**Sources:** [docs/cli.md:38-39](), [docs/cli.md:72-73]()

---

#### Q: Can I benchmark my own audio files?

**A:** Not directly with the CLI, but you can create a custom dataset. See [Creating Custom Datasets](#10.1) for the full process using `create_hf_dataset.py`.

**Quick answer:** Package your audio + ground truth as a HuggingFace dataset, then modify the download source.

**Sources:** [README.md:243-249]()

---

#### Q: How do I recover from interrupted commands?

**A:** All commands are resumable:

| Command | Resume Behavior |
|---------|----------------|
| `download` | Doesn't re-download existing files |
| `run` | Skips samples with existing results (unless `--no-skip-existing`) |
| `ground-truth` | Skips samples with ground truth (unless `--force`) |
| `wer` | Skips samples with WER metrics (unless `--force-recalculate`) |
| `ground-truth review` | Saves progress in `_notes.jsonl`, resumes where you left off |

**Just re-run the same command:**

```bash
# Interrupted during benchmark
uv run stt-benchmark run --services deepgram,openai
# ^C (Ctrl+C)

# Resume - automatically skips completed samples
uv run stt-benchmark run --services deepgram,openai
```

**Sources:** [docs/cli.md:99-101](), [docs/cli.md:272-289]()

---

### Technical Questions

#### Q: Why are some services showing 0% transcripts in reports?

**A:** Either:
1. Service isn't configured (missing API key)
2. Service has 100% error rate (check logs)
3. Wrong database (using `--test` but looking at main DB)

**Diagnosis:**

```bash
# Check errors in database
sqlite3 stt_benchmark_data/results.db "
SELECT service_name, error, COUNT(*) 
FROM benchmark_results 
WHERE service_name = 'deepgram' 
GROUP BY error;
"

# If all show errors, check API key
grep DEEPGRAM_API_KEY .env

# Test service works
uv run stt-benchmark run --test --services deepgram --limit 1 --no-skip-existing
```

**Sources:** [docs/analysis.md:88-102]()

---

#### Q: Can I customize VAD sensitivity?

**A:** Yes, with `--vad-stop-secs`:

```bash
# More sensitive (faster to trigger stop)
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.1

# Default (balanced)
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.2

# Less sensitive (wait longer for silence)
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.5
```

**Trade-off:**
- Lower = Faster TTFS measurement, may cut off speech
- Higher = More accurate speech detection, slower TTFS

**Sources:** [docs/cli.md:73-74](), [docs/cli.md:102-103]()

---

#### Q: Where are semantic WER reasoning traces stored?

**A:** In the `semantic_wer_traces` table:

```bash
# View traces for a specific sample
sqlite3 stt_benchmark_data/results.db "
SELECT sample_id, service_name, reasoning 
FROM semantic_wer_traces 
WHERE sample_id = 'f3464b75' 
  AND service_name = 'deepgram';
"

# Export all traces for debugging
sqlite3 -header -csv stt_benchmark_data/results.db \
  "SELECT * FROM semantic_wer_traces WHERE service_name = 'deepgram'" \
  > deepgram_traces.csv
```

**Traces include:**
- Claude's analysis of each error
- Explanation of why differences were counted/ignored
- Full normalized text comparison

**Sources:** [README.md:214-221]()

---

#### Q: How do I test a new STT service?

**A:**

1. Add API key to `.env`
2. Add service factory to [src/stt_benchmark/services.py]()
3. Test in isolation:

```bash
# Test transcription works
uv run stt-benchmark run --test --services myservice --limit 5 --no-skip-existing

# Import ground truth to test DB
uv run stt-benchmark ground-truth import \
  stt_benchmark_data/ground_truth_runs/<run_id>.jsonl --test

# Test WER calculation
uv run stt-benchmark wer --test --services myservice

# View test results
uv run stt-benchmark report --test --service myservice

# If all works, run on main database
uv run stt-benchmark run --services myservice
uv run stt-benchmark wer --services myservice
```

**Sources:** [docs/cli.md:532-577]()

---

### Data and Results Questions

#### Q: How do I share my benchmark results?

**A:** Two approaches:

**1. Export provider-specific data (no competitor info):**
```bash
uv run stt-benchmark export -s deepgram -o ./deepgram_results
# Creates CSV, JSON, and README for Deepgram only
```

**2. Export full database:**
```bash
# Copy entire database
cp stt_benchmark_data/results.db shared_results.db

# Or export all tables to CSV
for table in samples benchmark_results ground_truths wer_metrics; do
  sqlite3 -header -csv stt_benchmark_data/results.db \
    "SELECT * FROM $table" > ${table}.csv
done
```

**Sources:** [docs/cli.md:425-500](), [docs/analysis.md:346-363]()

---

#### Q: Can I compare different models from the same service?

**A:** Yes, by using the `--model` parameter:

```bash
# Benchmark with specific model
uv run stt-benchmark run --services deepgram --model nova-2
uv run stt-benchmark run --services deepgram --model nova-3

# Calculate WER for each
uv run stt-benchmark wer --services deepgram --model nova-2
uv run stt-benchmark wer --services deepgram --model nova-3

# Reports will show both models separately
uv run stt-benchmark report
```

**Note:** Model support depends on service implementation in [src/stt_benchmark/services.py]().

**Sources:** [docs/cli.md:96-97](), [docs/cli.md:332-333]()

---

#### Q: What does "Pooled WER" mean and why does it differ from "WER Mean"?

**A:**

| Metric | Calculation | When Higher |
|--------|-------------|-------------|
| **WER Mean** | Average of all per-sample WERs | Many small errors across all samples |
| **Pooled WER** | Total errors ÷ Total reference words | Few samples with many errors |

**Example:**

```
Sample 1: 100 words, 5 errors → WER = 5%
Sample 2: 10 words, 0 errors  → WER = 0%

WER Mean = (5% + 0%) / 2 = 2.5%
Pooled WER = 5 errors / 110 words = 4.5%
```

**Pooled WER** is more stable with small sample sizes because it doesn't give equal weight to short samples.

**Sources:** [README.md:43-44](), [docs/analysis.md:259-263]()

---

### Troubleshooting Specific Services

#### Q: Service X is showing very high WER—is this correct?

**Diagnostic workflow:**

```bash
# 1. Check sample size
sqlite3 stt_benchmark_data/results.db "
SELECT COUNT(*) FROM wer_metrics WHERE service_name = 'servicex';
"
# Need 100+ samples for reliability

# 2. Check for systematic errors
uv run stt-benchmark report --service servicex --errors 20
# Look at worst samples - pattern or random?

# 3. Compare to ground truth
sqlite3 stt_benchmark_data/results.db "
SELECT 
  s.id,
  br.transcription as service_output,
  gt.transcription as ground_truth
FROM samples s
JOIN benchmark_results br ON s.id = br.sample_id
JOIN ground_truths gt ON s.id = gt.sample_id
WHERE br.service_name = 'servicex'
ORDER BY RANDOM()
LIMIT 5;
"

# 4. Check if ground truth is accurate
uv run stt-benchmark ground-truth review <run_id>
# Listen to samples and verify ground truth

# 5. Test with fresh ground truth
uv run stt-benchmark ground-truth iterate --samples 100
uv run stt-benchmark ground-truth review <new_run_id>
uv run stt-benchmark ground-truth import <new_run_id>.jsonl --force
uv run stt-benchmark wer --services servicex --force-recalculate
```

**Sources:** [docs/analysis.md:283-297]()

---

#### Q: Why is my TTFS measurement inconsistent across runs?

**A:** TTFS can vary due to:

1. **Network latency variation** - Run more samples to get stable percentiles
2. **VAD sensitivity** - Ensure `--vad-stop-secs` is consistent
3. **Service load** - Time of day affects API response times
4. **Different audio samples** - TTFS varies by sample length/complexity

**Getting consistent measurements:**

```bash
# 1. Use same VAD setting
uv run stt-benchmark run --services deepgram --vad-stop-secs 0.2

# 2. Use larger sample size (variance decreases)
# 100+ samples recommended

# 3. Compare using percentiles, not individual samples
uv run stt-benchmark report
# Look at P95/P99, not individual TTFS values

# 4. Re-benchmark same samples for comparison
uv run stt-benchmark run --services deepgram --no-skip-existing --limit 50
# Run twice, compare consistency
```

**Sources:** [README.md:96-127](), [docs/analysis.md:240-248]()

---

This troubleshooting guide covers the most common issues. For additional help:
- Check command-specific documentation: [CLI Commands Reference](#3)
- Review workflow examples: [Workflows & Best Practices](#6)
- Examine database schema: [Database Schema](#8.1)
- Ask in GitHub Issues: https://github.com/pipecat-ai/stt-benchmark/issues