<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/Open-AgentRL · page 5 Evaluation System · fetched 2026-11-13 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/desktop_env/desktop_env.py](OSWorld-main/desktop_env/desktop_env.py)
- [OSWorld-main/desktop_env/evaluators/README.md](OSWorld-main/desktop_env/evaluators/README.md)
- [OSWorld-main/desktop_env/evaluators/__init__.py](OSWorld-main/desktop_env/evaluators/__init__.py)

</details>



The Evaluation System in OSWorld provides a flexible, modular framework for assessing whether desktop automation tasks have been successfully completed. Unlike traditional benchmarks that rely on final answer verification, OSWorld's evaluation system must verify complex state changes across the entire desktop environment including file systems, browser state, application configurations, and system settings.

## Overview

The evaluation framework consists of three primary components: **metric functions** that define how to compare actual and expected states, **getter functions** that retrieve state from various sources in the VM, and **task configurations** that compose these components into complete evaluators. Each task specifies its own evaluation logic by selecting appropriate metrics and getters from the available library.

### High-Level Evaluation Architecture

```mermaid
graph TB
    subgraph "Task Configuration"
        TaskConfig["task_config JSON<br/>evaluator field"]
        MetricSpec["metric function(s)<br/>func field"]
        GetterSpec["getter function(s)<br/>result/expected fields"]
        OptionsSpec["metric options<br/>options field"]
    end
    
    subgraph "Evaluation Execution"
        DesktopEnvEvaluate["DesktopEnv.evaluate()"]
        PostConfig["postconfig setup<br/>optional pre-evaluation tasks"]
        GetterExecution["Execute getters<br/>retrieve VM state"]
        MetricExecution["Execute metrics<br/>compare states"]
    end
    
    subgraph "State Retrieval Layer"
        PythonController["PythonController<br/>VM command execution"]
        ChromeGetter["Chrome getters<br/>browser state"]
        FileGetter["File getters<br/>filesystem state"]
        AppGetter["Application getters<br/>app-specific state"]
        SystemGetter["System getters<br/>system state"]
    end
    
    subgraph "Data Sources in VM"
        ChromeData["Chrome DevTools Protocol<br/>:9222 + local files"]
        FileSystem["File System<br/>via HTTP :5000"]
        AppConfigs["Application Configs<br/>preferences, databases"]
        SystemState["System State<br/>commands, processes"]
    end
    
    subgraph "Evaluation Output"
        Score["Score: 0.0 - 1.0<br/>float or aggregated"]
    end
    
    TaskConfig --> DesktopEnvEvaluate
    MetricSpec --> DesktopEnvEvaluate
    GetterSpec --> DesktopEnvEvaluate
    OptionsSpec --> DesktopEnvEvaluate
    
    DesktopEnvEvaluate --> PostConfig
    PostConfig --> GetterExecution
    GetterExecution --> ChromeGetter
    GetterExecution --> FileGetter
    GetterExecution --> AppGetter
    GetterExecution --> SystemGetter
    
    ChromeGetter --> PythonController
    FileGetter --> PythonController
    AppGetter --> PythonController
    SystemGetter --> PythonController
    
    PythonController --> ChromeData
    PythonController --> FileSystem
    PythonController --> AppConfigs
    PythonController --> SystemState
    
    GetterExecution --> MetricExecution
    MetricExecution --> Score
```

**Sources**: [desktop_env/desktop_env.py:425-488](), [desktop_env/evaluators/README.md:1-11]()
</thinking>

The evaluation workflow begins when `DesktopEnv.evaluate()` is called after an agent completes a task. The system first executes any postconfig setup operations, then invokes getter functions to retrieve the actual state from the VM, compares this state against expected values using metric functions, and finally produces a normalized score between 0.0 and 1.0.

**Sources**: [desktop_env/desktop_env.py:425-488]()

## Evaluation Workflow

The evaluation process is invoked after an agent completes a task by calling `DesktopEnv.evaluate()`. The method orchestrates the complete verification workflow, from retrieving VM state to computing the final score.

### Evaluation Method Flow

```mermaid
sequenceDiagram
    participant Agent
    participant DesktopEnv
    participant SetupController
    participant Getters
    participant PythonController
    participant VM
    participant Metrics
    
    Agent->>DesktopEnv: evaluate()
    
    Note over DesktopEnv: Check for special actions
    alt Last action is FAIL
        DesktopEnv->>DesktopEnv: Return 0 (unless infeasible task)
    end
    
    DesktopEnv->>SetupController: setup(postconfig)
    SetupController->>VM: Execute post-evaluation setup
    VM-->>SetupController: Setup complete
    
    loop For each metric
        DesktopEnv->>Getters: result_getter(env, config)
        Getters->>PythonController: Request VM state
        PythonController->>VM: Query via HTTP :5000 or CDP :9222
        VM-->>PythonController: State data
        PythonController-->>Getters: Parsed state
        Getters-->>DesktopEnv: result_state
        
        alt Expected state defined
            DesktopEnv->>Getters: expected_getter(env, config)
            Getters-->>DesktopEnv: expected_state
        end
        
        DesktopEnv->>Metrics: metric(result, expected, options)
        Metrics-->>DesktopEnv: score (0.0-1.0)
    end
    
    Note over DesktopEnv: Aggregate multiple metrics<br/>using conjunction (and/or)
    
    DesktopEnv-->>Agent: Final score (0.0-1.0)
```

**Sources**: [desktop_env/desktop_env.py:425-488]()

### Evaluation Configuration in Task JSON

Each task defines its evaluation logic in the task configuration JSON file. The evaluator configuration specifies which metrics and getters to use:

```json
{
  "evaluator": {
    "func": "string_match",
    "result": {
      "type": "chrome_bookmark_url",
      "keyword": "github"
    },
    "expected": {
      "type": "exact_match",
      "value": "https://github.com/"
    },
    "options": {
      "ignore_case": true
    }
  }
}
```

**Evaluator Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `func` | `str` or `list[str]` | Yes | Metric function name(s) from `desktop_env.evaluators.metrics` |
| `result` | `dict` or `list[dict]` | Yes | Getter configuration(s) for retrieving actual state |
| `expected` | `dict` or `list[dict]` | No | Getter configuration(s) for expected state (if metric requires comparison) |
| `options` | `dict` or `list[dict]` | No | Additional options passed to metric function |
| `conj` | `str` ("and" or "or") | No | How to combine multiple metrics (default: "and") |
| `postconfig` | `list[dict]` | No | Setup operations to run before evaluation |

**Sources**: [desktop_env/desktop_env.py:334-379]()

### Multiple Metrics Evaluation

Tasks can specify multiple metrics that must all pass (conjunction "and") or any one pass (conjunction "or"). When using multiple metrics, all fields must be lists of the same length:

```json
{
  "evaluator": {
    "func": ["string_match", "file_exists"],
    "conj": "and",
    "result": [
      {"type": "chrome_bookmark_url", "keyword": "example"},
      {"type": "vm_file", "path": "/home/user/document.txt"}
    ],
    "expected": [
      {"type": "exact_match", "value": "https://example.com"},
      null
    ],
    "options": [
      {"ignore_case": true},
      {}
    ]
  }
}
```

With `conj: "and"`, all metrics must return 1.0 for the evaluation to pass. With `conj: "or"`, any metric returning 1.0 causes the evaluation to pass. For "and" conjunction, the final score is the average of all metric scores. For "or" conjunction, the final score is the maximum.

**Sources**: [desktop_env/desktop_env.py:445-473]()

### Special Evaluation Cases

The evaluation system handles several special cases:

**Infeasible Tasks**: If `func` is `"infeasible"`, the task expects the agent to recognize it cannot be completed. The evaluation returns 1.0 if the last action is `"FAIL"`, otherwise 0.

**Early Termination**: If the last action is `"FAIL"` for normal tasks, evaluation returns 0 without executing getters.

**Postconfig Setup**: The `postconfig` field allows tasks to perform additional setup before evaluation, such as closing applications, navigating to specific pages, or triggering background processes to complete.

**Sources**: [desktop_env/desktop_env.py:430-443]()

## Getter Functions

Getter functions retrieve state from the VM environment to enable verification. The `desktop_env.evaluators.getters` module provides a comprehensive library of getters organized by category. Each getter is invoked with the `DesktopEnv` instance and a configuration dictionary.

### Getter Architecture

```mermaid
graph TB
    subgraph "Getter Invocation"
        EvaluateMethod["DesktopEnv.evaluate()"]
        GetterConfig["Getter Config<br/>type + parameters"]
    end
    
    subgraph "Getter Registry"
        GettersModule["desktop_env.evaluators.getters"]
        ChromeGetters["get_chrome_*<br/>Browser state"]
        FileGetters["get_vm_file<br/>get_cache_file<br/>get_cloud_file"]
        SystemGetters["get_screen_size<br/>get_terminal<br/>get_execute_command_result"]
        AppGetters["get_vlc_*<br/>get_vscode_*<br/>get_libreoffice_*<br/>get_gimp_*"]
    end
    
    subgraph "PythonController Interface"
        PythonController["PythonController<br/>VM command execution"]
        HTTPEndpoint["HTTP Server :5000<br/>File access, commands"]
        CDPEndpoint["Chrome DevTools Protocol :9222<br/>Browser automation"]
    end
    
    subgraph "VM State Sources"
        FileSystem["File System<br/>/home/user, /tmp, etc."]
        ChromeState["Chrome Local State<br/>~/.config/google-chrome/"]
        AppState["Application State<br/>Config files, databases"]
        SystemCommands["System Commands<br/>Execution results"]
    end
    
    EvaluateMethod --> GetterConfig
    GetterConfig --> GettersModule
    
    GettersModule --> ChromeGetters
    GettersModule --> FileGetters
    GettersModule --> SystemGetters
    GettersModule --> AppGetters
    
    ChromeGetters --> PythonController
    FileGetters --> PythonController
    SystemGetters --> PythonController
    AppGetters --> PythonController
    
    PythonController --> HTTPEndpoint
    PythonController --> CDPEndpoint
    
    HTTPEndpoint --> FileSystem
    HTTPEndpoint --> SystemCommands
    CDPEndpoint --> ChromeState
    ChromeGetters --> ChromeState
    FileGetters --> FileSystem
    SystemGetters --> SystemCommands
    AppGetters --> AppState
```

**Sources**: [desktop_env/evaluators/getters/__init__.py:1-6](), [desktop_env/desktop_env.py:349-357]()

### Getter Categories

The getter library is organized into four primary categories:

| Category | Prefix | Purpose | Example Getters |
|----------|--------|---------|-----------------|
| **Chrome** | `get_chrome_*` | Browser state: bookmarks, history, tabs, cookies | `get_chrome_bookmark_url`, `get_chrome_tabs` |
| **File** | `get_*_file` | File system access across VM, cache, and cloud | `get_vm_file`, `get_cache_file`, `get_cloud_file` |
| **System** | `get_*` | System state and command execution | `get_screen_size`, `get_execute_command_result` |
| **Application** | `get_app_*` | Application-specific state | `get_vlc_playlist`, `get_vscode_extensions` |

Each getter function follows the signature:
```python
def get_<getter_name>(env: gym.Env, config: Dict[str, Any]) -> Any
```

The `config` parameter contains getter-specific configuration, such as file paths, keywords for filtering, or application-specific parameters.

**Sources**: [desktop_env/evaluators/getters/__init__.py:1-6]()

### Common Getter Patterns

**File Getters**: Retrieve file contents from various locations:
- `get_vm_file`: Reads file from VM filesystem via HTTP server
- `get_cache_file`: Reads file from local cache directory
- `get_cloud_file`: Downloads file from cloud storage (e.g., Google Drive)

Configuration example:
```json
{
  "type": "vm_file",
  "path": "/home/user/document.txt",
  "encoding": "utf-8"
}
```

**Chrome Getters**: Access browser state through multiple methods:
- Chrome DevTools Protocol (CDP) for active session data
- Local Chrome configuration files for persistent state

Configuration example:
```json
{
  "type": "chrome_bookmark_url",
  "keyword": "github",
  "subfolder": "Bookmarks Bar"
}
```

**System Command Getters**: Execute commands and return results:

Configuration example:
```json
{
  "type": "execute_command_result",
  "command": "ls -la /home/user",
  "timeout": 10
}
```

**Sources**: [desktop_env/evaluators/README.md:82-167]()

## Metric Functions

Metric functions compare actual and expected states to determine task success. The `desktop_env.evaluators.metrics` module provides a library of comparison functions that return scores between 0.0 (failure) and 1.0 (success).

### Metric Function Interface

All metric functions follow one of two signatures:

```python
# Binary comparison with expected value
def metric_name(result: Any, expected: Any, **options) -> float:
    pass

# Unary verification without expected value
def metric_name(result: Any, **options) -> float:
    pass
```

The `result` parameter contains the actual state retrieved by getters, `expected` contains the expected state (if applicable), and `options` contains metric-specific configuration.

### Common Metric Functions

| Metric Function | Purpose | Returns | Typical Use Cases |
|-----------------|---------|---------|-------------------|
| `string_match` | Compare text strings with optional fuzzy matching | 1.0 if match, 0.0 otherwise | File contents, command outputs |
| `file_exists` | Check if file exists at path | 1.0 if exists, 0.0 otherwise | File creation tasks |
| `compare_table` | Compare spreadsheet/table data with flexible rules | 0.0-1.0 based on match percentage | LibreOffice Calc tasks |
| `url_match` | Compare URLs with protocol/domain flexibility | 1.0 if match, 0.0 otherwise | Browser navigation tasks |
| `list_contains` | Check if list contains expected items | 0.0-1.0 based on coverage | Bookmark lists, playlist contents |
| `exact_match` | Exact equality comparison | 1.0 if equal, 0.0 otherwise | Numeric values, precise strings |

**Sources**: [desktop_env/evaluators/README.md:56-80]()

### Metric Options

Most metrics accept options that customize comparison behavior:

**string_match options:**
- `ignore_case`: Case-insensitive comparison (default: False)
- `fuzzy`: Enable fuzzy string matching (default: False)
- `threshold`: Fuzzy match threshold 0.0-1.0 (default: 0.8)

**compare_table options:**
- `rules`: List of comparison rules for table verification
- `sheet_idx`: Which sheet to extract from workbook
- Rules can specify exact matches, pattern matches, or computed comparisons

**list_contains options:**
- `partial`: Allow partial list matching (default: False)
- `order_matters`: Require exact ordering (default: False)

**Sources**: [desktop_env/evaluators/README.md:56-80]()

### Complex Metric: compare_table

The `compare_table` metric enables sophisticated verification of spreadsheet data for LibreOffice Calc tasks. It accepts two file paths and a list of rules that define how to compare different aspects of the spreadsheet.

**Rule Types:**

| Rule Type | Purpose | Configuration |
|-----------|---------|---------------|
| `sheet_data` | Compare internal cell values via pandas | `sheet_idx`, `tolerance` for numeric comparison |
| `sheet_print` | Compare displayed cell values via CSV export | `sheet_idx`, requires CSV file download |
| `sheet_count` | Verify number of sheets | `expected_count` |
| `cell_value` | Check specific cell value | `cell_address`, `expected_value`, matching method |
| `formula` | Verify cell formula | `cell_address`, `expected_formula` |

Example rule configuration:
```json
{
  "type": "sheet_data",
  "sheet_idx": "RI0",
  "tolerance": 0.01
}
```

The `sheet_idx` notation supports:
- `RIx`: x-th sheet from result file (0-indexed)
- `RNname`: Sheet named "name" from result file
- `EIx`: x-th sheet from expected file
- `ENname`: Sheet named "name" from expected file

**Sources**: [desktop_env/evaluators/README.md:56-80]()

## Metrics and Experiment Tracking

The evaluation infrastructure integrates with Weights & Biases (wandb) for real-time metrics logging and experiment tracking. This enables monitoring of both in-training evaluation (during RL training) and final evaluation runs.

### Weights & Biases Integration

```mermaid
graph TB
    subgraph "Evaluation Sources"
        MATH_EVAL["Math/Science Evaluation<br/>avg@32, pass@32, maj@32"]
        CODE_EVAL["Code Evaluation<br/>LiveCodeBench metrics"]
        TRAINING_EVAL["In-Training Evaluation<br/>Every 10 RL steps"]
    end
    
    subgraph "Metrics Aggregation"
        PER_PROBLEM["Per-Problem Metrics<br/>Individual correctness"]
        PER_BENCHMARK["Per-Benchmark Metrics<br/>AIME2024, AIME2025, GPQA"]
        AGGREGATE["Aggregate Metrics<br/>Cross-benchmark averages"]
    end
    
    subgraph "Weights & Biases"
        WANDB_PROJECT["W&B Project<br/>Experiment organization"]
        DASHBOARDS["Real-Time Dashboards<br/>Metrics visualization"]
        COMPARISON["Cross-Run Comparison<br/>Model performance"]
    end
    
    MATH_EVAL --> PER_PROBLEM
    CODE_EVAL --> PER_PROBLEM
    TRAINING_EVAL --> PER_PROBLEM
    
    PER_PROBLEM --> PER_BENCHMARK
    PER_BENCHMARK --> AGGREGATE
    
    PER_PROBLEM --> WANDB_PROJECT
    PER_BENCHMARK --> WANDB_PROJECT
    AGGREGATE --> WANDB_PROJECT
    
    WANDB_PROJECT --> DASHBOARDS
    WANDB_PROJECT --> COMPARISON
```

**Sources**: [README.md:122](), [README.md:138]()

### Metrics Dashboard

The Weights & Biases dashboard displays hierarchical metrics:

**Per-Problem Metrics:**
- Individual problem correctness (binary)
- Problem-specific sampling statistics
- Tool usage patterns (for agentic problems)

**Per-Benchmark Metrics:**
- Benchmark-level aggregate scores
- Distribution of correctness across problems
- Sampling metric comparisons (avg@32 vs pass@32 vs maj@32)

**Cross-Benchmark Metrics:**
- Overall performance trends
- Domain-specific performance (math vs science vs code)
- Training progression (in-training evaluation)

### In-Training Evaluation

During RL training with [recipe/demystify/grpo_tcr_qwen3_4b.sh]() or [recipe/demystify/grpo_tcr_qwen2_7b.sh](), benchmarks are evaluated every 10 training steps. This enables:

- Real-time monitoring of model improvements
- Early detection of performance degradation
- Checkpoint selection based on benchmark performance
- Correlation analysis between training metrics and evaluation performance

**Sources**: [README.md:111](), [README.md:122]()

### Results Interpretation

The evaluation system produces multiple complementary metrics that should be interpreted together:

| Metric Type | Key Indicators | Interpretation |
|-------------|----------------|----------------|
| **Sampling Metrics** | avg@32, pass@32, maj@32 | Consistency (avg), capability (pass), reliability (maj) |
| **Code Execution** | Test pass rates | Functional correctness of generated code |
| **Training Curves** | Per-step evaluation | Learning dynamics and optimal checkpoint selection |

High `pass@32` with low `maj@32` indicates the model can solve problems but lacks consistency. High `avg@32` indicates reliable performance across attempts. Code execution metrics directly measure functional correctness against test cases.

**Sources**: [README.md:138]()

### Published Results

The evaluation infrastructure was used to generate results reported in the research paper. Key findings for DemyAgent-4B:

| Benchmark | Score | Metric |
|-----------|-------|--------|
| AIME2024 | 72.6 | pass@32 |
| AIME2025 | 70.0 | pass@32 |
| GPQA-Diamond | 58.5 | pass@32 |
| LiveCodeBench-v6 | 26.8 | Official evaluation |

These results demonstrate that the evaluation infrastructure successfully measures agentic reasoning capabilities across diverse domains. Despite having only 4B parameters, DemyAgent-4B achieves competitive or superior performance compared to larger models (14B-32B parameters).

**Sources**: [README.md:150-174]()

---

