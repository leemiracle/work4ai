<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/batch_rl · page 9 Testing and Validation · fetched 2026-11-24 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/tests/atari_init_test.py](batch_rl/tests/atari_init_test.py)
- [batch_rl/tests/fixed_replay_runner_test.py](batch_rl/tests/fixed_replay_runner_test.py)

</details>



## Purpose and Scope

This document describes the testing infrastructure and validation procedures for the batch_rl repository. It covers running automated tests, validating system components, and debugging common issues during installation and execution.

For information about configuring experiments, see [Configuration System](#8). For information about the execution pipelines being tested, see [Core Systems Architecture](#3).

---

## Test Infrastructure Overview

The batch_rl repository uses TensorFlow's testing framework (`tf.test.TestCase`) to validate system components. Tests are located in the `batch_rl/tests/` directory and verify:

- Environment initialization and ROM compatibility
- Agent creation and configuration
- Runner execution pipelines
- File I/O operations (checkpoints, logs, replay data)

### Test Framework Architecture

```mermaid
graph TB
    subgraph "Test Base Infrastructure"
        TFTest["tf.test.TestCase<br/>TensorFlow test base class"]
    end
    
    subgraph "Test Classes"
        AtariTest["AtariInitTest<br/>tests/atari_init_test.py"]
        FRTest["FixedReplayRunnerIntegrationTest<br/>tests/fixed_replay_runner_test.py"]
        
        TFTest -->|"extends"| AtariTest
        TFTest -->|"extends"| FRTest
    end
    
    subgraph "Test Setup"
        AtariTest -->|"setUp()"| AtariSetup["Configure FLAGS<br/>Set base_dir<br/>Set gin_files<br/>Set gin_bindings"]
        FRTest -->|"setUp()"| FRSetup["Configure FLAGS<br/>Set base_dir<br/>Create checkpoint/log dirs"]
    end
    
    subgraph "Test Execution"
        AtariSetup -->|"test_atari_init()"| TrainMain["train.main([])"]
        FRSetup -->|"testIntegrationFixedReplayREM()"| FRTrainMain["fixed_replay.train.main([])"]
        
        TrainMain -->|"cleanup"| Cleanup1["shutil.rmtree(base_dir)"]
        FRTrainMain -->|"verifyFilesCreated()"| Verify["Check checkpoints<br/>Check logs"]
        Verify -->|"cleanup"| Cleanup2["shutil.rmtree(base_dir)"]
    end
    
    subgraph "System Under Test"
        TrainMain -.->|"invokes"| BaseTrain["baselines/train.py<br/>create_agent()<br/>create_runner()"]
        FRTrainMain -.->|"invokes"| FRTrain["fixed_replay/train.py<br/>create_agent()<br/>create_runner()"]
    end
```

**Sources:** [batch_rl/tests/atari_init_test.py:1-54](), [batch_rl/tests/fixed_replay_runner_test.py:1-85]()

---

## Available Tests

### Atari Initialization Test

The `AtariInitTest` validates that the system can properly initialize an Atari environment and create a DQN agent without runtime errors.

| Test Component | Configuration | Purpose |
|----------------|---------------|---------|
| **Test Class** | `AtariInitTest` | Validates baseline agent initialization |
| **Configuration File** | `batch_rl/baselines/configs/dqn.gin` | Standard DQN configuration |
| **Key Bindings** | `Runner.num_iterations=0` | Prevents actual training execution |
| | `WrappedReplayBuffer.replay_capacity=100` | Reduces memory requirements |
| **Execution** | `train.main([])` | Invokes baseline training entry point |

**Test Implementation:**
```
Location: batch_rl/tests/atari_init_test.py:46-49
Method: test_atari_init()
Validates: Agent initialization completes without errors
```

This test uses minimal configuration to verify the core initialization path works correctly. By setting `num_iterations=0`, it skips the training loop and only validates that:
- Gin configuration parsing succeeds
- Atari environment can be created
- Agent instantiation completes
- Replay buffer allocation succeeds

**Sources:** [batch_rl/tests/atari_init_test.py:31-49]()

### Fixed Replay Runner Integration Test

The `FixedReplayRunnerIntegrationTest` performs end-to-end validation of the offline training pipeline with the REM agent.

| Test Component | Configuration | Purpose |
|----------------|---------------|---------|
| **Test Class** | `FixedReplayRunnerIntegrationTest` | Validates fixed replay training |
| **Configuration File** | `batch_rl/fixed_replay/configs/rem.gin` | REM agent configuration |
| **Key Bindings** | `create_runner.schedule='continuous_train_and_eval'` | Run mode selection |
| | `FixedReplayRunner.training_steps=100` | Minimal training steps |
| | `FixedReplayRunner.evaluation_steps=10` | Minimal evaluation steps |
| | `FixedReplayRunner.num_iterations=1` | Single iteration |
| **Agent Type** | `multi_head_dqn` | REM uses multi-head architecture |

**Test Flow:**

```mermaid
graph LR
    subgraph "Test Setup Phase"
        SetupFlags["quickFixedReplayREMFlags()<br/>Configure gin_files, bindings<br/>Set agent_name"]
        SetupDirs["setUp()<br/>Create base_dir<br/>Define checkpoint_dir<br/>Define logging_dir"]
    end
    
    subgraph "Execution Phase"
        RunTrain["fixed_replay.train.main([])<br/>Load replay_dir<br/>Create FixedReplayBuffer<br/>Create MultiHeadDQNAgent<br/>Run FixedReplayRunner"]
    end
    
    subgraph "Verification Phase"
        CheckCkpt["Verify checkpoint files:<br/>ckpt.0<br/>checkpoint<br/>sentinel_checkpoint_complete.0"]
        CheckLogs["Verify log files:<br/>log_0"]
    end
    
    subgraph "Cleanup Phase"
        Remove["shutil.rmtree(base_dir)"]
    end
    
    SetupDirs --> SetupFlags
    SetupFlags --> RunTrain
    RunTrain --> CheckCkpt
    RunTrain --> CheckLogs
    CheckCkpt --> Remove
    CheckLogs --> Remove
```

**File Verification Logic:**
The test validates that the training process creates expected artifacts:
- **Checkpoint files:** [batch_rl/tests/fixed_replay_runner_test.py:61-68]()
  - `ckpt.0` - TensorFlow checkpoint data
  - `checkpoint` - Checkpoint metadata
  - `sentinel_checkpoint_complete.0` - Completion marker
- **Log files:** [batch_rl/tests/fixed_replay_runner_test.py:70]()
  - `log_0` - Training/evaluation statistics

**Sources:** [batch_rl/tests/fixed_replay_runner_test.py:32-82]()

---

## Running Tests

### Command-Line Execution

Tests can be executed using Python's test framework or TensorFlow's test runner:

```bash
# Run all tests
python -m pytest batch_rl/tests/

# Run specific test file
python -m tensorflow.test.main batch_rl/tests/atari_init_test.py

# Run with TensorFlow test command
python batch_rl/tests/atari_init_test.py
```

### Test Requirements

**For Atari Initialization Test:**
- Atari ROM files installed (see [Getting Started](#2))
- TensorFlow 1.x environment
- Dopamine framework

**For Fixed Replay Runner Test:**
- All requirements from Atari Initialization Test
- Pre-collected replay data directory
- Must set `FLAGS.replay_dir` to valid replay dataset

```bash
# Example: Run Fixed Replay test with replay data
python batch_rl/tests/fixed_replay_runner_test.py \
  --replay_dir=/path/to/replay/dataset/Pong/1
```

### Test Configuration via Flags

Both tests use `absl.flags.FLAGS` for configuration:

| Flag | Purpose | Set By |
|------|---------|--------|
| `base_dir` | Test output directory | `setUp()` - auto-generated timestamp path |
| `gin_files` | Configuration files | Test-specific (dqn.gin or rem.gin) |
| `gin_bindings` | Runtime parameter overrides | Test-specific constraints |
| `alsologtostderr` | Enable console logging | Set to `True` for test visibility |
| `replay_dir` | Path to replay dataset | User-provided (FixedReplay tests only) |
| `agent_name` | Agent type identifier | Test-specific (e.g., 'multi_head_dqn') |

**Sources:** [batch_rl/tests/atari_init_test.py:33-44](), [batch_rl/tests/fixed_replay_runner_test.py:37-56]()

---

## Validation Strategies

### Component Initialization Validation

The test suite validates that system components initialize correctly in isolation:

```mermaid
graph TB
    subgraph "Validation Chain"
        GinParse["Gin Configuration Parsing<br/>gin_files loaded<br/>gin_bindings applied"]
        EnvCreate["Environment Creation<br/>atari_lib.create_atari_environment()<br/>ROM loading<br/>Wrapper application"]
        AgentCreate["Agent Instantiation<br/>Network creation<br/>Optimizer setup<br/>Variable initialization"]
        BufferCreate["Replay Buffer Creation<br/>Memory allocation<br/>Data structure setup"]
        RunnerCreate["Runner Initialization<br/>Agent-environment binding<br/>Checkpoint restoration"]
    end
    
    GinParse --> EnvCreate
    EnvCreate --> AgentCreate
    AgentCreate --> BufferCreate
    BufferCreate --> RunnerCreate
    
    GinParse -.->|"Failure"| ConfigError["Configuration Error:<br/>Invalid parameters<br/>Missing bindings"]
    EnvCreate -.->|"Failure"| EnvError["Environment Error:<br/>Missing ROMs<br/>ALE initialization"]
    AgentCreate -.->|"Failure"| AgentError["Agent Error:<br/>Network build failure<br/>TensorFlow errors"]
    BufferCreate -.->|"Failure"| BufferError["Buffer Error:<br/>OOM<br/>Invalid capacity"]
```

### End-to-End Pipeline Validation

The `FixedReplayRunnerIntegrationTest` validates complete execution flow:

1. **Configuration Loading:** Gin files parse successfully
2. **Data Loading:** Fixed replay buffer loads from `replay_dir`
3. **Training Execution:** Agent performs training steps
4. **Checkpoint Persistence:** Checkpoint files written to disk
5. **Logging Persistence:** Training logs written to disk
6. **Cleanup:** Temporary directories removed

**Sources:** [batch_rl/tests/fixed_replay_runner_test.py:72-81]()

### File System Validation

The `verifyFilesCreated()` method validates output artifacts:

```mermaid
graph TB
    subgraph "Checkpoint Verification"
        CheckBase["os.path.exists(checkpoint_dir)"]
        CheckCkpt["os.path.exists('ckpt.0')"]
        CheckMeta["os.path.exists('checkpoint')"]
        CheckSent["os.path.exists('sentinel_checkpoint_complete.0')"]
        
        CheckBase --> CheckCkpt
        CheckBase --> CheckMeta
        CheckBase --> CheckSent
    end
    
    subgraph "Log Verification"
        CheckLogBase["os.path.exists(logging_dir)"]
        CheckLog0["os.path.exists('log_0')"]
        
        CheckLogBase --> CheckLog0
    end
    
    CheckCkpt -.->|"Assert"| Pass1["Checkpoint data exists"]
    CheckMeta -.->|"Assert"| Pass2["Metadata exists"]
    CheckSent -.->|"Assert"| Pass3["Completion marker exists"]
    CheckLog0 -.->|"Assert"| Pass4["Training log exists"]
```

**Sources:** [batch_rl/tests/fixed_replay_runner_test.py:58-70]()

---

## Common Issues and Debugging

### Missing Atari ROMs

**Symptom:** Tests fail with ALE initialization errors

**Solution:**
```bash
# Install ROMs using ale-py
pip install ale-py
ale-import-roms /path/to/ROMS/

# Or use AutoROM
pip install autorom[accept-rom-license]
```

See [Getting Started](#2) for detailed ROM installation instructions.

### Memory Issues

**Symptom:** OOM (Out of Memory) errors during test execution

**Configuration Fix:**
```python
# Reduce replay buffer capacity in test
FLAGS.gin_bindings = [
    'WrappedReplayBuffer.replay_capacity=100'
]
```

This is already implemented in [batch_rl/tests/atari_init_test.py:42]()

### Replay Directory Not Found

**Symptom:** FixedReplayRunnerTest fails with directory access errors

**Diagnosis:**
```python
# Test requires replay_dir flag
assert FLAGS.replay_dir is not None, 'Please provide a replay directory'
```

**Solution:**
```bash
# Provide valid replay directory
python batch_rl/tests/fixed_replay_runner_test.py \
  --replay_dir=/path/to/DQN/replay/dataset/GameName/1
```

**Sources:** [batch_rl/tests/fixed_replay_runner_test.py:74]()

### TensorFlow Compatibility Issues

**Symptom:** Import errors or deprecation warnings

**Validation:**
```python
import tensorflow.compat.v1 as tf
# All tests use TF 1.x compatibility mode
```

The repository requires TensorFlow 1.x API. Ensure you're using the compatibility interface.

### Temporary Directory Cleanup

**Expected Behavior:**
Tests create timestamped directories in `/tmp/batch_rl_tests/` and automatically clean them up after execution:

```python
# Automatic cleanup
shutil.rmtree(FLAGS.base_dir)
```

If tests fail mid-execution, manual cleanup may be required:
```bash
rm -rf /tmp/batch_rl_tests/
```

**Sources:** [batch_rl/tests/atari_init_test.py:35-37](), [batch_rl/tests/atari_init_test.py:49](), [batch_rl/tests/fixed_replay_runner_test.py:81]()

---

## Test Execution Patterns

### Minimal Configuration Pattern

Tests use minimal configurations to reduce execution time and resource requirements:

```mermaid
graph LR
    subgraph "Production Configuration"
        ProdIter["num_iterations=200"]
        ProdSteps["training_steps=250000"]
        ProdCap["replay_capacity=1000000"]
    end
    
    subgraph "Test Configuration"
        TestIter["num_iterations=0-1"]
        TestSteps["training_steps=100"]
        TestCap["replay_capacity=100"]
    end
    
    ProdIter -.->|"Reduced"| TestIter
    ProdSteps -.->|"Reduced"| TestSteps
    ProdCap -.->|"Reduced"| TestCap
```

This pattern ensures tests:
- Execute quickly (seconds instead of hours)
- Use minimal memory
- Validate initialization without full training

**Sources:** [batch_rl/tests/atari_init_test.py:40-42](), [batch_rl/tests/fixed_replay_runner_test.py:47-53]()

### Flag-Based Configuration Pattern

All tests follow the same configuration pattern:

```python
# 1. Set base output directory
FLAGS.base_dir = os.path.join('/tmp/batch_rl_tests', timestamp)

# 2. Specify gin configuration files
FLAGS.gin_files = ['path/to/config.gin']

# 3. Override specific parameters
FLAGS.gin_bindings = [
    'Parameter1=value1',
    'Parameter2=value2'
]

# 4. Enable logging
FLAGS.alsologtostderr = True
```

This pattern separates base configuration (gin files) from test-specific overrides (gin bindings), enabling reuse of production configurations with test-appropriate constraints.

**Sources:** [batch_rl/tests/atari_init_test.py:33-44](), [batch_rl/tests/fixed_replay_runner_test.py:45-56]()

---

