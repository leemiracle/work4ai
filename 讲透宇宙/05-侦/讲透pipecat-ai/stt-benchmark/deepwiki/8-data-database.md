<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · page 8 Data & Database · fetched 2026-11-25 -->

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

