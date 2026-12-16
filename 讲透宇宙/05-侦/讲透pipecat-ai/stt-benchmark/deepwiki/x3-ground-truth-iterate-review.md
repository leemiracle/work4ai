<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · extra page ground-truth iterate & review · fetched 2026-11-25 -->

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

