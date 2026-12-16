<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vlash · page 10 Troubleshooting · fetched 2026-11-22 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vlash/run.py](vlash/run.py)

</details>



This page provides solutions to common issues encountered when using VLASH. For training-specific problems such as CUDA out of memory or checkpoint loading errors, see [Training Issues](#10.1). For inference-specific problems such as latency or robot connection errors, see [Inference Issues](#10.2).

This page covers:
- General setup and environment issues
- Configuration file problems
- Dependency and compatibility errors
- Common error messages across both training and inference

## Quick Diagnosis

The following flowchart helps identify the category of your issue:

```mermaid
graph TD
    Start["Issue Encountered"]
    Install["Installation/Setup Phase"]
    Config["Configuration Phase"]
    Train["Training Phase"]
    Inference["Inference Phase"]
    
    Start --> Phase{"Which phase?"}
    Phase -->|"pip install -e ."| Install
    Phase -->|"Writing YAML"| Config
    Phase -->|"vlash train"| Train
    Phase -->|"vlash run"| Inference
    
    Install --> InstallType{"Error type?"}
    InstallType -->|"Dependency conflicts"| DepIssue["See Dependency Issues"]
    InstallType -->|"CUDA/GPU problems"| GPUSetup["See GPU Setup"]
    InstallType -->|"FFmpeg missing"| FFmpegIssue["See FFmpeg Installation"]
    
    Config --> ConfigType{"Error type?"}
    ConfigType -->|"YAML syntax error"| YAMLErr["See YAML Syntax"]
    ConfigType -->|"Missing fields"| MissingFields["See Configuration Validation"]
    ConfigType -->|"Path not found"| PathErr["See Path Resolution"]
    
    Train --> TrainPage["See Training Issues (10.1)"]
    Inference --> InfPage["See Inference Issues (10.2)"]
```

**Sources:** [README.md:42-67](), [vlash/run.py:463-523]()

## Installation and Environment Issues

### FFmpeg Not Found

**Symptom:** Error when installing or running VLASH: `ffmpeg: command not found` or video decoding failures.

**Cause:** VLASH requires FFmpeg for video processing in datasets. The system FFmpeg may be outdated or missing.

**Solution:**

Install FFmpeg through conda as specified in the installation instructions:

```bash
conda install ffmpeg=7.1.1 -c conda-forge
```

Verify installation:

```bash
ffmpeg -version
```

**Sources:** [README.md:42-47]()

### Python Version Incompatibility

**Symptom:** Import errors, syntax errors, or dependency conflicts during installation.

**Cause:** VLASH requires Python 3.10 specifically for compatibility with LeRobot and PEFT.

**Solution:**

Create a fresh environment with the correct Python version:

```bash
conda create -n vlash python=3.10
conda activate vlash
```

Verify version:

```bash
python --version  # Should show Python 3.10.x
```

**Sources:** [README.md:43-44]()

### CUDA/PyTorch Version Mismatch

**Symptom:** Runtime errors like `CUDA error: no kernel image is available` or `undefined symbol` errors.

**Cause:** PyTorch CUDA version doesn't match system CUDA drivers.

**Solution:**

Check your CUDA version:

```bash
nvidia-smi  # Look at "CUDA Version" in top right
```

Reinstall PyTorch with matching CUDA version. For CUDA 11.8:

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

For CUDA 12.1:

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

**Sources:** Project dependencies context

### Dependency Conflicts

**Symptom:** Pip resolver fails or reports conflicting dependencies during `pip install -e .`.

**Cause:** Incompatible versions of transformers, PEFT, or LeRobot packages.

**Solution:**

Install in a clean environment following the exact sequence:

```bash
conda create -n vlash_clean python=3.10
conda activate vlash_clean
conda install ffmpeg=7.1.1 -c conda-forge
pip install -e .
```

If conflicts persist, check for existing installations:

```bash
pip list | grep -E "transformers|peft|lerobot"
```

Uninstall conflicting packages before reinstalling VLASH.

**Sources:** [README.md:42-47]()

## Configuration Issues

### YAML Syntax Errors

**Symptom:** Error parsing configuration file with messages like `yaml.scanner.ScannerError` or `mapping values are not allowed here`.

**Cause:** Invalid YAML syntax in configuration file.

**Common Issues:**

| Issue | Example | Fix |
|-------|---------|-----|
| Inconsistent indentation | Mixed tabs/spaces | Use 2 spaces consistently |
| Missing colon | `key value` | Should be `key: value` |
| Unquoted special chars | `task: pick:place` | Use `task: "pick:place"` |
| Wrong list syntax | `- item1 - item2` | Each item on new line |

**Solution:**

Validate YAML syntax online or with Python:

```python
import yaml
with open("config.yaml") as f:
    yaml.safe_load(f)
```

**Sources:** Configuration examples context

### Task Description Placeholder Error

**Symptom:** Error message: `Please provide a language prompt (task description) in the config file`

**Cause:** The `single_task` field contains the placeholder value `<task description>` or is `null`.

**Solution:**

Replace placeholder with actual task description:

```yaml
# Wrong:
single_task: <task description>

# Wrong:
single_task: null

# Correct:
single_task: "pick up the cube and place it in the box"
```

**Sources:** [vlash/run.py:477-482]()

### Path Resolution Errors

**Symptom:** `FileNotFoundError` or `Path does not exist` errors when loading models or datasets.

**Solution Map:**

```mermaid
graph LR
    PathErr["Path Error"]
    
    PathErr --> CheckType{"What type?"}
    
    CheckType -->|"Model path"| ModelPath["Check policy.pretrained_path"]
    CheckType -->|"Dataset path"| DatasetPath["Check dataset.repo_id"]
    CheckType -->|"Output path"| OutputPath["Check save_dir"]
    
    ModelPath --> HF{"Hugging Face repo?"}
    HF -->|"Yes"| HFCheck["Verify: org/model-name format<br/>Check Hub connectivity"]
    HF -->|"No"| LocalCheck["Verify: absolute or relative path<br/>Check file exists"]
    
    DatasetPath --> DSCheck["Verify repo_id format<br/>Check dataset version"]
    
    OutputPath --> CreateDir["Create directory if missing<br/>Check write permissions"]
```

**Common Solutions:**

1. **Hugging Face paths:** Must use format `organization/model-name`
   ```yaml
   pretrained_path: "lerobot/pi0_base"
   ```

2. **Local paths:** Use absolute paths or paths relative to config file
   ```yaml
   pretrained_path: "/absolute/path/to/model"
   # or
   pretrained_path: "./relative/path/to/model"
   ```

3. **Output directories:** Ensure parent directory exists
   ```yaml
   save_dir: "./outputs/experiment_1"  # ./outputs/ must exist
   ```

**Sources:** Configuration structure context

### Missing Required Fields

**Symptom:** `KeyError` or validation errors about missing configuration fields.

**Required Fields by Mode:**

| Mode | Required Fields |
|------|----------------|
| Training | `dataset.repo_id`, `policy.type`, `policy.pretrained_path`, `save_dir` |
| Inference | `policy.pretrained_path`, `robot` config, `single_task` |

**Solution:**

Cross-reference your config against example configs:
- Training: [examples/train/pi05/async.yaml]()
- Inference: [examples/inference/async.yaml]()

Ensure all required top-level sections exist:
```yaml
# Training
dataset:
  repo_id: "..."
policy:
  type: "..."
  pretrained_path: "..."
training:
  # training params
save_dir: "..."

# Inference
policy:
  pretrained_path: "..."
robot:
  type: "..."
  # robot params
single_task: "..."
```

**Sources:** Configuration examples context

## Parameter Validation Errors

### Invalid Overlap Steps

**Symptom:** `AssertionError: n_action_steps must be greater than or equal to overlap_steps`

**Cause:** The `inference_overlap_steps` parameter exceeds the policy's `n_action_steps`.

**Solution:**

Check policy's chunk size and adjust overlap accordingly:

```yaml
# If policy has n_action_steps: 32
inference_overlap_steps: 4  # OK: 4 < 32
# inference_overlap_steps: 40  # ERROR: 40 > 32
```

For policies with shorter chunks (e.g., 16), reduce overlap proportionally:
```yaml
inference_overlap_steps: 2  # For n_action_steps: 16
```

**Sources:** [vlash/run.py:117-121]()

### Negative Parameters

**Symptom:** `AssertionError: overlap_steps must be non-negative` or similar for other parameters.

**Cause:** Configuration contains negative values for parameters that must be positive.

**Solution:**

Ensure all count/step parameters are non-negative:

```yaml
# Inference
inference_overlap_steps: 4  # Must be >= 0
action_quant_ratio: 1       # Must be >= 1
fps: 30                     # Must be > 0

# Training
max_delay_steps: 8          # Must be >= 0
batch_size: 8               # Must be > 0
```

**Sources:** [vlash/run.py:117-121]()

## Camera Configuration Issues

### Camera Name Mismatch

**Symptom:** `ValueError: Robot camera names must exactly match policy image feature names`

**Cause:** The robot's camera configuration doesn't match what the policy was trained with.

**Error Example:**
```
Robot cameras (with prefix): ['observation.images.top', 'observation.images.wrist']
Policy image features: ['observation.images.exterior', 'observation.images.wrist']
```

**Solution:**

The camera names in your robot config must **exactly** match the policy's expected names. Update robot configuration:

```yaml
# Wrong:
robot:
  cameras:
    top:  # Policy expects "exterior"
      ...

# Correct:
robot:
  cameras:
    exterior:  # Matches policy
      ...
```

**Workaround for Testing:**

If you want to test with different cameras, you must retrain the policy with the new camera configuration rather than trying to run a pre-trained policy with mismatched cameras.

**Sources:** [vlash/run.py:248-281]()

## Debug Logging and Diagnostics

### Enabling Verbose Logging

**Solution:**

Set logging level to DEBUG in your Python environment:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Or set environment variable before running:

```bash
export LOGLEVEL=DEBUG
vlash run config.yaml
```

**Sources:** [vlash/run.py:31]()

### Configuration Dump

**What it shows:** VLASH prints the full parsed configuration at startup.

**Location:** Look for `pformat(asdict(cfg))` output in logs after "INFO" level messages.

**Use:** Verify that all your YAML settings were parsed correctly and have expected values.

**Sources:** [vlash/run.py:474]()

### System Information Collection

When reporting issues, collect the following diagnostic information:

```bash
# Python and package versions
python --version
pip list | grep -E "torch|transformers|peft|lerobot"

# CUDA information
nvidia-smi
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'CUDA version: {torch.version.cuda}')"

# Environment
conda env export > environment.yml
# or
pip freeze > requirements.txt
```

**Sources:** General debugging practices

## Error Message Reference

Common error patterns and their meanings:

```mermaid
graph TB
    subgraph "Import Errors"
        NoModule["ModuleNotFoundError"]
        NoModule --> Missing["Missing dependency:<br/>pip install package"]
        NoModule --> WrongEnv["Wrong conda env:<br/>conda activate vlash"]
    end
    
    subgraph "Path Errors"
        FileNotFound["FileNotFoundError"]
        FileNotFound --> CheckPath["Check path spelling<br/>and existence"]
        FileNotFound --> CheckPerms["Check file permissions"]
    end
    
    subgraph "Value Errors"
        ValueError["ValueError"]
        ValueError --> ConfigCheck["Check configuration values<br/>against requirements"]
        ValueError --> TypeCheck["Check data types match<br/>expected format"]
    end
    
    subgraph "Runtime Errors"
        RuntimeError["RuntimeError:<br/>No chunk is currently executing"]
        RuntimeError --> AsyncErr["VLASHAsyncManager<br/>state error"]
    end
    
    subgraph "Assertion Errors"
        AssertionError["AssertionError"]
        AssertionError --> ParamCheck["Check parameter constraints:<br/>overlap_steps <= n_action_steps"]
    end
```

**Sources:** [vlash/run.py:117-121](), [vlash/run.py:170-172](), [vlash/run.py:248-281](), [vlash/run.py:477-482]()

## Getting Help

If issues persist after consulting this troubleshooting guide:

1. **Check existing GitHub issues:** Search for similar problems at the repository
2. **Provide complete information:**
   - Full error traceback
   - Configuration file (sanitized)
   - System information (Python, PyTorch, CUDA versions)
   - Steps to reproduce
3. **Minimal reproducible example:** Try to isolate the issue with simplest possible config

For training-specific issues like CUDA memory errors or checkpoint problems, see [Training Issues](#10.1).

For inference-specific issues like latency or robot connectivity, see [Inference Issues](#10.2).

**Sources:** [README.md]()

---

