<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · page 4 Agent Operation · fetched 2026-11-19 -->

# Agent Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [program.md](program.md)

</details>



## Purpose and Scope

This page documents how the AI agent (Claude, GPT-4, or similar LLM) conducts autonomous research within the autoresearch system. It covers the agent's operational workflow from initialization through continuous experimentation, including code modification strategies, experiment execution, result evaluation, and decision-making processes.

For details on the research loop structure, see [The Research Loop](#4.1). For experiment lifecycle details, see [Experiment Lifecycle](#4.2). For decision-making logic, see [Decision Making and Branch Management](#4.3). For error handling, see [Error Handling and Recovery](#4.4).

---

## Agent Initialization

The agent begins operation by reading [program.md:1-18]() and working with the human to establish a research session. The initialization sequence involves:

### Setup Steps

| Step | Action | Purpose |
|------|--------|---------|
| 1 | Agree on run tag | Create unique branch identifier (e.g., `mar5`) [program.md:9]() |
| 2 | Create branch | `git checkout -b autoresearch/<tag>` from master [program.md:10]() |
| 3 | Read in-scope files | Load `README.md`, `prepare.py`, `train.py` into context [program.md:11-14]() |
| 4 | Verify data exists | Check `~/.cache/autoresearch/` for shards and tokenizer [program.md:15]() |
| 5 | Initialize `results.tsv` | Create log file with header row only [program.md:16]() |
| 6 | Confirm setup | Get human approval to proceed [program.md:17]() |

#### Baseline Run

Per [program.md:39](), the agent **must** execute a baseline run as the first experiment:

> Your very first run should always be to establish the baseline, so you will run the training script as is.

The baseline run:
1. Executes `train.py` without modifications.
2. Records actual measured metrics to `results.tsv`.
3. Establishes the starting point for comparison.

**Agent Initialization Flow**

```mermaid
graph TB
    Start["Agent Starts"]
    ReadProgram["Read program.md<br/>Lines 1-114"]
    ProposeTag["Propose run tag<br/>(e.g., 'mar5')"]
    CreateBranch["Execute:<br/>git checkout -b autoresearch/TAG"]
    
    ReadFiles["Load context:<br/>README.md<br/>prepare.py<br/>train.py"]
    
    CheckCache{"Verify:<br/>~/.cache/autoresearch/<br/>exists?"}
    
    TellHuman["Inform human:<br/>'Run uv run prepare.py'"]
    
    InitTSV["Create results.tsv<br/>Header row only"]
    
    RunBaseline["Execute baseline:<br/>uv run train.py<br/>Record to results.tsv"]
    
    InitTSV --> RunBaseline
    RunBaseline --> Confirm
    
    Confirm["Get confirmation<br/>from human"]
    
    BeginLoop["Start autonomous<br/>experiment loop"]
    
    Start --> ReadProgram
    ReadProgram --> ProposeTag
    ProposeTag --> CreateBranch
    CreateBranch --> ReadFiles
    ReadFiles --> CheckCache
    
    CheckCache -->|"No"| TellHuman
    CheckCache -->|"Yes"| InitTSV
    TellHuman --> InitTSV
    
    Confirm --> BeginLoop
```

**Sources:** [program.md:6-18](), [program.md:39]()

---

## The Autonomous Research Loop

Once initialized, the agent enters an infinite loop executing the protocol defined in [program.md:90-111](). The loop operates **continuously and autonomously** without human intervention until manually stopped.

### Loop Structure

The core loop follows eight steps, repeated indefinitely:

```mermaid
stateDiagram-v2
    [*] --> CheckGitState
    
    CheckGitState: "1. git log --oneline -1<br/>Check current commit"
    
    CheckGitState --> ModifyTrain
    
    ModifyTrain: "2. Edit train.py<br/>Implement experimental idea"
    
    ModifyTrain --> GitCommit
    
    GitCommit: "3. git commit -m 'description'"
    
    GitCommit --> RunExperiment
    
    RunExperiment: "4. uv run train.py > run.log 2>&1<br/>Execute training (5 min)"
    
    RunExperiment --> ExtractResults
    
    ExtractResults: "5. grep '^val_bpb:|^peak_vram_mb:' run.log<br/>Parse metrics"
    
    ExtractResults --> RecordTSV
    
    RecordTSV: "6. Append row to results.tsv<br/>commit | val_bpb | memory_gb | status | desc"
    
    RecordTSV --> EvaluateImprovement
    
    state decision <<choice>>
    EvaluateImprovement: "7. Compare val_bpb<br/>to previous best"
    EvaluateImprovement --> decision
    
    decision --> KeepCommit: "val_bpb < previous"
    decision --> DiscardCommit: "val_bpb >= previous"
    
    KeepCommit: "8a. Keep git commit<br/>Branch advances<br/>status='keep'"
    
    DiscardCommit: "8b. git reset HEAD~1<br/>Revert changes<br/>status='discard'"
    
    KeepCommit --> CheckGitState
    DiscardCommit --> CheckGitState
    
    CheckGitState --> [*]: "Human interrupt ONLY"
```

### Loop Invariants

The loop maintains these invariants:

1. **No human intervention required** - Agent never pauses to ask "should I continue?" [program.md:112]()
2. **Time budget fixed** - Every experiment runs for exactly 300 seconds training time [program.md:23]()
3. **Single branch advancement** - Git branch moves forward only on improvements [program.md:103]()
4. **Complete logging** - All experiments (keep/discard/crash) recorded in `results.tsv` [program.md:102]()

**Sources:** [program.md:90-111](), [program.md:23]()

---

## Code Modification Process

The agent modifies **only** `train.py`. All other files are read-only. The modification scope is defined in [program.md:25-31]().

### Permitted Modifications

| Component | Examples | Constraints |
|-----------|----------|-------------|
| **Model Architecture** | Layer count, hidden size, attention heads, MLP ratios | Must fit in VRAM [program.md:35]() |
| **Optimizer** | Algorithm, learning rate, weight decay, momentum | Must converge in 5 minutes [program.md:33]() |
| **Hyperparameters** | Batch size, gradient accumulation, dropout | Respect time budget [program.md:23]() |
| **Training Loop** | Learning rate schedules, warmup/warmdown, loss functions | Must complete evaluation [program.md:31]() |

### Prohibited Modifications

The agent **cannot**:
- Modify `prepare.py` - contains data loading and training constants [program.md:29]()
- Install new packages beyond `pyproject.toml` [program.md:30]()
- Change the evaluation harness - `evaluate_bpb` function in `prepare.py` is ground truth [program.md:31]()

### Modification Strategy

The agent proposes changes based on:
- Research ideas from code comments and referenced papers.
- Previous experiment outcomes in `results.tsv`.
- **Simplicity criterion**: All else being equal, simpler is better. A small improvement that adds ugly complexity is not worth it [program.md:37]().

**Code Modification Decision Tree**

```mermaid
graph TB
    AnalyzeTrain["Analyze train.py<br/>GPT class<br/>MuonAdamW class<br/>Training loop"]
    
    ReviewResults["Review results.tsv<br/>Identify patterns<br/>Best val_bpb so far"]
    
    GenerateIdea["Generate experiment idea"]
    
    CheckScope{"Modification<br/>within train.py?"}
    
    CheckDeps{"Requires new<br/>dependencies?"}
    
    CheckEval{"Modifies<br/>evaluate_bpb?"}
    
    EstimateComplexity["Estimate<br/>complexity vs.<br/>expected gain"]
    
    SimpleCriterion{"Complexity<br/>justified?"}
    
    ImplementChange["Edit train.py<br/>Implement change"]
    
    SkipIdea["Skip idea<br/>Try different approach"]
    
    AnalyzeTrain --> ReviewResults
    ReviewResults --> GenerateIdea
    GenerateIdea --> CheckScope
    
    CheckScope -->|"No"| SkipIdea
    CheckScope -->|"Yes"| CheckDeps
    
    CheckDeps -->|"Yes"| SkipIdea
    CheckDeps -->|"No"| CheckEval
    
    CheckEval -->|"Yes"| SkipIdea
    CheckEval -->|"No"| EstimateComplexity
    
    EstimateComplexity --> SimpleCriterion
    SimpleCriterion -->|"Too complex"| SkipIdea
    SimpleCriterion -->|"Justified"| ImplementChange
    
    SkipIdea --> GenerateIdea
```

**Sources:** [program.md:25-31](), [program.md:37]()

---

## Experiment Execution

The agent executes experiments using a fixed command pattern defined in [program.md:99]().

### Execution Command

```bash
uv run train.py > run.log 2>&1
```

Key aspects:
- **Output redirection:** All stdout/stderr captured in `run.log`.
- **No terminal output:** Prevents context flooding.
- **No `tee` usage:** Agent must read `run.log` after completion [program.md:99]().

### Execution Timeline

```mermaid
gantt
    title Experiment Execution Timeline
    dateFormat X
    axisFormat %M:%S
    
    section Startup
    "Python import<br/>torch.compile" :startup, 0, 90
    
    section Training
    "Model training<br/>TIME_BUDGET=300s" :training, 90, 300
    
    section Evaluation
    "evaluate_bpb()" :eval, 390, 30
    
    section Finalization
    "Print summary<br/>Write logs" :final, 420, 15
    
    section Total
    "Expected: ~7 min<br/>Timeout: 10 min" :milestone, 435, 0
```

### Output Parsing

The agent extracts metrics using [program.md:100]():

```bash
grep "^val_bpb:\|^peak_vram_mb:" run.log
```

Expected output format includes `val_bpb`, `training_seconds`, `peak_vram_mb`, and `mfu_percent` [program.md:46-56]().

**Metric Extraction and Logging**

```mermaid
sequenceDiagram
    participant Agent
    participant Shell
    participant train_py as "train.py"
    participant run_log as "run.log"
    participant results_tsv as "results.tsv"
    
    Agent->>Shell: "uv run train.py > run.log 2>&1"
    activate Shell
    
    Shell->>train_py: "Execute"
    activate train_py
    
    train_py->>run_log: "Write training logs"
    train_py->>run_log: "Write: val_bpb: X.XXXXXX"
    train_py->>run_log: "Write: peak_vram_mb: XXXXX.X"
    
    deactivate train_py
    Shell-->>Agent: "Exit code"
    deactivate Shell
    
    Agent->>run_log: "grep '^val_bpb:|^peak_vram_mb:'"
    run_log-->>Agent: "val_bpb: 0.993200<br/>peak_vram_mb: 45200.5"
    
    Agent->>Agent: "Parse metrics<br/>Convert MB to GB"
    
    Agent->>results_tsv: "Append row:<br/>b2c3d4e\\t0.993200\\t44.1\\tkeep\\tIncrease LR"
```

**Sources:** [program.md:99-100](), [program.md:46-56]()

---

## Result Evaluation and Decision Making

The agent evaluates experiment outcomes by comparing `val_bpb` against the previous best value. Lower is better.

### Decision Criteria

The decision logic from [program.md:103-104]():

```python
if new_val_bpb < previous_best_val_bpb:
    # KEEP: Advance branch, status='keep'
else:
    # DISCARD: Revert changes, status='discard'
    # git reset HEAD~1
```

### Results TSV Format

Each experiment is logged to `results.tsv` (tab-separated) with the format defined in [program.md:66-88]():

| Column | Type | Description |
|--------|------|-------------|
| `commit` | string | 7-character git hash [program.md:74]() |
| `val_bpb` | float | Validation bits per byte (0.000000 for crashes) [program.md:75]() |
| `memory_gb` | float | Peak VRAM in GB, round to .1f [program.md:76]() |
| `status` | enum | `keep`, `discard`, or `crash` [program.md:77]() |
| `description` | string | Short text description [program.md:78]() |

**Sources:** [program.md:66-88](), [program.md:103-104]()

---

## Git Operations and Branch Management

The agent uses Git to track experiments and maintain a clean history of improvements.

### Git Workflow per Experiment

```mermaid
graph LR
    subgraph "Before Experiment"
        CheckState["git log --oneline -1<br/>Record current commit"]
        ModifyCode["Edit train.py"]
        Commit["git commit -m 'description'<br/>Get commit hash"]
    end
    
    subgraph "After Experiment"
        ParseResults["Parse val_bpb from run.log"]
        Decision{"val_bpb<br/>improved?"}
        Keep["status='keep'<br/>Branch advances<br/>Commit preserved"]
        Discard["git reset HEAD~1<br/>status='discard'<br/>Revert to previous"]
    end
    
    CheckState --> ModifyCode
    ModifyCode --> Commit
    Commit --> ParseResults
    ParseResults --> Decision
    Decision -->|"Yes"| Keep
    Decision -->|"No"| Discard
```

### Git Commands

| Operation | Command | When Used |
|-----------|---------|-----------|
| Check state | `git log --oneline -1` | Step 1: Before each experiment [program.md:96]() |
| Commit changes | `git commit -m "description"` | Step 3: After modifying train.py [program.md:98]() |
| Revert on discard | `git reset HEAD~1` | Step 10: When val_bpb doesn't improve [program.md:104]() |

The `results.tsv` file is untracked by Git [program.md:102]().

**Sources:** [program.md:96-104]()

---

## Continuous Operation

The agent runs **indefinitely** until manually interrupted. This is critical for overnight research.

### Non-Stop Directive

From [program.md:112]():

> **NEVER STOP**: Once the experiment loop has begun (after the initial setup), do NOT pause to ask the human if you should continue. ... The human might be asleep, or gone from a computer and expects you to continue working *indefinitely* until you are manually stopped.

### Expected Throughput

From [program.md:114]():
- Each experiment: ~5 minutes training time.
- Experiments per hour: ~12.
- Overnight (8 hours): ~100 experiments.

### Timeout Handling

From [program.md:108]():
- Each experiment should take ~5 minutes total.
- Timeout threshold: 10 minutes.
- Action on timeout: Kill process, treat as failure (discard and revert).

**Sources:** [program.md:108-114]()

---

## Error Handling and Recovery

The agent must handle crashes, timeouts, and OOM errors without human intervention. See [Error Handling and Recovery](#4.4) for details.

### Crash Handling Logic

From [program.md:101, 110]():
1. If `grep` output is empty, the run crashed.
2. Run `tail -n 50 run.log` to read the stack trace.
3. If the bug is a simple typo/import error, fix it and re-run.
4. If the idea is fundamentally broken (e.g., OOM), skip it, log "crash", and move on.

**Crash Handling Logic**

```mermaid
graph TB
    CrashDetected["Experiment crashed<br/>or timeout"]
    
    AnalyzeCause["Analyze error:<br/>Read run.log<br/>Check error type"]
    
    IsDumb{"Simple fix?<br/>(typo, import)"}
    
    FixBug["Fix bug<br/>Same commit"]
    ReRun["Re-run:<br/>uv run train.py"]
    
    LogCrash["Log to results.tsv:<br/>status='crash'<br/>val_bpb=0.000000<br/>memory_gb=0.0"]
    
    Revert["git reset HEAD~1<br/>Revert changes"]
    
    NextIdea["Generate next<br/>experiment idea"]
    
    CrashDetected --> AnalyzeCause
    AnalyzeCause --> IsDumb
    
    IsDumb -->|"Yes"| FixBug
    IsDumb -->|"No"| LogCrash
    
    FixBug --> ReRun
    ReRun --> CrashDetected
    
    LogCrash --> Revert
    Revert --> NextIdea
```

**Sources:** [program.md:101](), [program.md:110]()

---

