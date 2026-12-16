<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/stt-benchmark · page 11 Troubleshooting & FAQ · fetched 2026-11-25 -->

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