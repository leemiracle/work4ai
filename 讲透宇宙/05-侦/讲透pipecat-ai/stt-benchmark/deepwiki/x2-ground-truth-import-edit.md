<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · extra page ground-truth import & edit · fetched 2026-11-25 -->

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

