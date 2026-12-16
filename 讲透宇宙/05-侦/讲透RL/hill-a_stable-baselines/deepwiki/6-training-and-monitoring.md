<!-- source: DeepWiki mcp.deepwiki.com · repo hill-a/stable-baselines · page 6 Training and Monitoring · fetched 2026-11-13 -->

# Training and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_tests.sh](scripts/run_tests.sh)
- [setup.cfg](setup.cfg)
- [stable_baselines/logger.py](stable_baselines/logger.py)
- [tests/test_common.py](tests/test_common.py)
- [tests/test_logger.py](tests/test_logger.py)
- [tests/test_tensorboard.py](tests/test_tensorboard.py)

</details>



This document covers the comprehensive training and monitoring infrastructure in stable-baselines, including logging systems, progress tracking, performance monitoring, and result analysis capabilities. The system provides multiple output formats for training metrics, integrates seamlessly with all reinforcement learning algorithms, and offers tools for analyzing training progress and model performance.

For detailed information about the training loop mechanics and callbacks, see [Training Process](#6.1). For specific logging configuration and monitoring setup, see [Logging and Monitoring](#6.2). For model evaluation and results analysis, see [Evaluation and Results](#6.3).

## System Architecture

The training and monitoring system in stable-baselines is built around a flexible logging infrastructure that captures training metrics, algorithm performance data, and diagnostic information across multiple output formats.

### Training and Monitoring Overview

```mermaid
graph TB
    subgraph "RL Algorithms"
        ALG_A2C["A2C"]
        ALG_PPO2["PPO2"] 
        ALG_DQN["DQN"]
        ALG_DDPG["DDPG"]
        ALG_SAC["SAC"]
        ALG_OTHER["TRPO, TD3, ACER, etc."]
    end
    
    subgraph "Core Logger System"
        LOGGER_CORE["Logger"]
        LOGGER_API["Logger API<br/>logkv, logkv_mean, dumpkvs"]
        LOGGER_CONFIG["configure()<br/>reset()"]
    end
    
    subgraph "Output Writers"
        WRITER_HUMAN["HumanOutputFormat<br/>Terminal & Log Files"]
        WRITER_TB["TensorBoardOutputFormat<br/>TensorBoard Events"]
        WRITER_CSV["CSVOutputFormat<br/>progress.csv"]
        WRITER_JSON["JSONOutputFormat<br/>progress.json"]
    end
    
    subgraph "Data Readers"
        READER_TB["read_tb()<br/>TensorBoard Data"]
        READER_CSV["read_csv()<br/>CSV Analysis"]
        READER_JSON["read_json()<br/>JSON Analysis"]
    end
    
    subgraph "Monitoring Features"
        PROFILING["ProfileKV<br/>Performance Profiling"]
        CALLBACKS["Training Callbacks"]
        TENSORBOARD["TensorBoard Integration"]
    end
    
    ALG_A2C --> LOGGER_API
    ALG_PPO2 --> LOGGER_API
    ALG_DQN --> LOGGER_API
    ALG_DDPG --> LOGGER_API
    ALG_SAC --> LOGGER_API
    ALG_OTHER --> LOGGER_API
    
    LOGGER_API --> LOGGER_CORE
    LOGGER_CONFIG --> LOGGER_CORE
    
    LOGGER_CORE --> WRITER_HUMAN
    LOGGER_CORE --> WRITER_TB
    LOGGER_CORE --> WRITER_CSV
    LOGGER_CORE --> WRITER_JSON
    
    WRITER_TB --> READER_TB
    WRITER_CSV --> READER_CSV
    WRITER_JSON --> READER_JSON
    
    LOGGER_CORE --> PROFILING
    LOGGER_API --> CALLBACKS
    WRITER_TB --> TENSORBOARD
```

Sources: [stable_baselines/logger.py:1-746](), [tests/test_tensorboard.py:1-52]()

## Logger System Architecture

The logging system is built around a modular architecture with multiple output format writers that can operate simultaneously during training.

### Logger Components and Data Flow

```mermaid
graph LR
    subgraph "Training Code"
        TRAIN_LOOP["Training Loop"]
        METRICS["Metrics Collection<br/>episode_reward<br/>episode_length<br/>learning_rate"]
    end
    
    subgraph "Logger API Layer"
        API_LOGKV["logkv(key, val)"]
        API_LOGKV_MEAN["logkv_mean(key, val)"]
        API_DUMPKVS["dumpkvs()"]
        API_LOG["log(), info(), warn()"]
    end
    
    subgraph "Logger Core"
        LOGGER_CLASS["Logger"]
        NAME2VAL["name2val<br/>defaultdict(float)"]
        NAME2CNT["name2cnt<br/>defaultdict(int)"]
        OUTPUT_FORMATS["output_formats<br/>List[KVWriter]"]
    end
    
    subgraph "Output Format Writers"
        HUMAN["HumanOutputFormat<br/>writekvs()"]
        TB["TensorBoardOutputFormat<br/>writekvs()"]
        CSV["CSVOutputFormat<br/>writekvs()"]
        JSON["JSONOutputFormat<br/>writekvs()"]
    end
    
    subgraph "Output Destinations"
        STDOUT["sys.stdout"]
        LOG_FILE["log.txt"]
        TB_EVENTS["events.*"]
        CSV_FILE["progress.csv"]
        JSON_FILE["progress.json"]
    end
    
    TRAIN_LOOP --> METRICS
    METRICS --> API_LOGKV
    METRICS --> API_LOGKV_MEAN
    
    API_LOGKV --> LOGGER_CLASS
    API_LOGKV_MEAN --> LOGGER_CLASS
    API_DUMPKVS --> LOGGER_CLASS
    API_LOG --> LOGGER_CLASS
    
    LOGGER_CLASS --> NAME2VAL
    LOGGER_CLASS --> NAME2CNT
    LOGGER_CLASS --> OUTPUT_FORMATS
    
    OUTPUT_FORMATS --> HUMAN
    OUTPUT_FORMATS --> TB
    OUTPUT_FORMATS --> CSV
    OUTPUT_FORMATS --> JSON
    
    HUMAN --> STDOUT
    HUMAN --> LOG_FILE
    TB --> TB_EVENTS
    CSV --> CSV_FILE
    JSON --> JSON_FILE
```

Sources: [stable_baselines/logger.py:457-569](), [stable_baselines/logger.py:27-273]()

## Algorithm Integration

All stable-baselines algorithms integrate with the logging system through standardized API calls during training.

### Algorithm Logging Integration

| Algorithm | TensorBoard Support | Key Metrics Logged | Configuration |
|-----------|-------------------|---------------------|---------------|
| `A2C` | Yes | `episode_reward`, `episode_length`, `learning_rate`, `value_loss` | `tensorboard_log` parameter |
| `PPO2` | Yes | `episode_reward`, `episode_length`, `policy_loss`, `value_loss` | `tensorboard_log` parameter |
| `DQN` | Yes | `episode_reward`, `episode_length`, `mean_q_value`, `learning_rate` | `tensorboard_log` parameter |
| `DDPG` | Yes | `episode_reward`, `episode_length`, `actor_loss`, `critic_loss` | `tensorboard_log` parameter |
| `SAC` | Yes | `episode_reward`, `episode_length`, `actor_loss`, `critic_loss` | `tensorboard_log` parameter |
| `TD3` | Yes | `episode_reward`, `episode_length`, `actor_loss`, `critic_loss` | `tensorboard_log` parameter |
| `TRPO` | Yes | `episode_reward`, `episode_length`, `policy_loss`, `kl_divergence` | `tensorboard_log` parameter |

All algorithms automatically create incremental log directories (e.g., `PPO2_1`, `PPO2_2`) when using the same `tb_log_name` parameter across multiple training runs.

Sources: [tests/test_tensorboard.py:13-52]()

## Output Format Configuration

The logging system supports multiple simultaneous output formats configured through the `configure()` function or environment variables.

### Available Output Formats

```mermaid
graph TB
    subgraph "Configuration"
        CONFIG_FUNC["configure(folder, format_strs)"]
        ENV_LOGDIR["OPENAI_LOGDIR"]
        ENV_FORMAT["OPENAI_LOG_FORMAT"]
        ENV_FORMAT_MPI["OPENAI_LOG_FORMAT_MPI"]
    end
    
    subgraph "Format Types"
        FMT_STDOUT["'stdout'<br/>Terminal Output"]
        FMT_LOG["'log'<br/>Human Readable File"]
        FMT_JSON["'json'<br/>Machine Readable"]
        FMT_CSV["'csv'<br/>Spreadsheet Compatible"]
        FMT_TB["'tensorboard'<br/>TensorBoard Events"]
    end
    
    subgraph "Output Files"
        FILE_LOG["log.txt"]
        FILE_JSON["progress.json"]
        FILE_CSV["progress.csv"]
        DIR_TB["tb/"]
    end
    
    CONFIG_FUNC --> FMT_STDOUT
    CONFIG_FUNC --> FMT_LOG
    CONFIG_FUNC --> FMT_JSON
    CONFIG_FUNC --> FMT_CSV
    CONFIG_FUNC --> FMT_TB
    
    ENV_LOGDIR --> CONFIG_FUNC
    ENV_FORMAT --> CONFIG_FUNC
    ENV_FORMAT_MPI --> CONFIG_FUNC
    
    FMT_LOG --> FILE_LOG
    FMT_JSON --> FILE_JSON
    FMT_CSV --> FILE_CSV
    FMT_TB --> DIR_TB
```

**Default Configuration:** `['stdout', 'log', 'csv']` for rank 0 processes, `['log']` for MPI worker processes.

**Configuration Examples:**
- Single format: `configure(format_strs=['tensorboard'])`
- Multiple formats: `configure(format_strs=['stdout', 'csv', 'tensorboard'])`
- Environment variable: `export OPENAI_LOG_FORMAT="stdout,tensorboard,csv"`

Sources: [stable_baselines/logger.py:572-600](), [stable_baselines/logger.py:251-273]()

## Data Reading and Analysis

The system provides utilities for reading and analyzing logged training data across all supported formats.

### Data Reading Functions

```mermaid
graph LR
    subgraph "Log Files"
        TB_FILES["events.*<br/>TensorBoard Files"]
        CSV_FILES["progress.csv<br/>CSV Files"]
        JSON_FILES["progress.json<br/>JSON Files"]
    end
    
    subgraph "Reader Functions"
        READ_TB["read_tb(path)<br/>Returns pandas.DataFrame"]
        READ_CSV["read_csv(fname)<br/>Returns pandas.DataFrame"]
        READ_JSON["read_json(fname)<br/>Returns pandas.DataFrame"]
    end
    
    subgraph "Analysis"
        PANDAS_DF["pandas.DataFrame<br/>Unified Data Format"]
        ANALYSIS["Data Analysis<br/>Plotting, Statistics"]
    end
    
    TB_FILES --> READ_TB
    CSV_FILES --> READ_CSV
    JSON_FILES --> READ_JSON
    
    READ_TB --> PANDAS_DF
    READ_CSV --> PANDAS_DF
    READ_JSON --> PANDAS_DF
    
    PANDAS_DF --> ANALYSIS
```

**Key Reader Features:**
- `read_tb()` handles both individual TensorBoard files and directories containing multiple event files
- `read_csv()` and `read_json()` provide direct pandas DataFrame integration
- All readers return standardized pandas DataFrames for consistent analysis workflows

Sources: [stable_baselines/logger.py:681-742]()

## Performance Monitoring

The logging system includes built-in performance profiling capabilities for monitoring training efficiency and identifying bottlenecks.

### Profiling System

The `ProfileKV` context manager and `profile` decorator provide automatic timing measurement:

```python
# Context manager usage
with ProfileKV("training_step"):
    model.learn(1000)

# Decorator usage  
@profile("policy_update")
def update_policy():
    # policy update code
    pass
```

**Profiling Features:**
- Automatic timing accumulation across multiple calls
- Integration with standard logging output formats
- Support for nested profiling contexts
- Minimal performance overhead

Sources: [stable_baselines/logger.py:416-451]()

## MPI and Distributed Logging

The system handles multi-process training scenarios with MPI-aware logging configuration.

**MPI Features:**
- Rank-based log file naming (`log-rank001.txt`)
- Configurable per-rank output formats via `OPENAI_LOG_FORMAT_MPI`
- Automatic rank detection through `mpi_rank_or_zero()`
- Coordinated logging to prevent file conflicts

Sources: [stable_baselines/logger.py:586-595](), [stable_baselines/common/misc_util.py]()

---

