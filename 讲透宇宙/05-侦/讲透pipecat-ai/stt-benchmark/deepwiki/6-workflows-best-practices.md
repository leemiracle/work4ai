<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · page 6 Workflows & Best Practices · fetched 2026-11-25 -->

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

