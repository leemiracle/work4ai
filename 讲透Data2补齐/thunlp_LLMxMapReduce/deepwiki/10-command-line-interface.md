<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLMxMapReduce · page 10 Command Line Interface · fetched 2026-11-22 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [README.md](README.md)

</details>



This document covers the command line interface (CLI) for the LLMxMapReduce-V2 system, including shell script entry points, direct Python execution, argument specification, and configuration management. The CLI provides the primary method for executing the LLMxMapReduce pipeline from topic specification through survey generation.

For web-based execution through SurveyGO, see [Applications](#1.2). For configuration file management, see [Configuration](#4.2).

## CLI Architecture Overview

The LLMxMapReduce-V2 CLI system provides two primary execution paths: a shell script wrapper for simplified execution and direct Python invocation for advanced configuration.

```mermaid
graph TD
    User["User Input"] --> ShellScript["pipeline_start.sh"]
    User --> DirectPython["start_pipeline.py"]
    
    ShellScript --> EnvSetup["PYTHONPATH Setup"]
    ShellScript --> LogSetup["Log Directory Creation"]
    ShellScript --> PythonCall["Python Execution"]
    
    DirectPython --> ArgParse["parse_args()"]
    PythonCall --> ArgParse
    
    ArgParse --> Pipeline["EntirePipeline"]
    Pipeline --> EncodePipe["EncodePipeline"]
    Pipeline --> HiddenPipe["HiddenPipeline"] 
    Pipeline --> DecodePipe["DecodePipeline"]
    
    DecodePipe --> OutputFile["JSONL Output"]
    LogSetup --> LogFile["Timestamped Logs"]
```

**CLI Execution Flow from Shell to Pipeline Components**

Sources: [LLMxMapReduce_V2/scripts/pipeline_start.sh:1-17](), [LLMxMapReduce_V2/src/args.py:3-32]()

## Shell Script Interface

The primary CLI entry point is `pipeline_start.sh`, which provides a simplified interface for pipeline execution with automatic environment setup and logging.

### Basic Usage

```bash
./scripts/pipeline_start.sh "Your Research Topic" "output/results.jsonl"
```

The shell script requires two positional arguments:
- `topic`: Research topic for survey generation
- `output_file_path`: Path for JSONL output file

### Script Functionality

The shell script performs the following operations:

1. **Environment Setup**: Sets `PYTHONPATH` to include current directory [LLMxMapReduce_V2/scripts/pipeline_start.sh:1]()
2. **Logging Configuration**: Creates timestamped log directory and files [LLMxMapReduce_V2/scripts/pipeline_start.sh:5-9]()
3. **Python Execution**: Invokes `start_pipeline.py` with default parameters [LLMxMapReduce_V2/scripts/pipeline_start.sh:10-16]()

```mermaid
graph LR
    ScriptStart["pipeline_start.sh"] --> SetPath["export PYTHONPATH"]
    SetPath --> CreateLog["mkdir -p log_dir"]
    CreateLog --> CallPython["python start_pipeline.py"]
    
    CallPython --> TopicArg["--topic ${topic}"]
    CallPython --> OutputArg["--output_file ${output_file_path}"]
    CallPython --> ConfigArg["--config_file ./config/model_config.json"]
    CallPython --> BlockArg["--block_count 1"]
    CallPython --> DataArg["--data_num 1"]
    
    CallPython --> LogOutput["2>&1 | tee log_file"]
```

**Shell Script Parameter Flow and Default Configuration**

Sources: [LLMxMapReduce_V2/scripts/pipeline_start.sh:1-17]()

## Direct Python Interface

For advanced configuration, users can directly execute `start_pipeline.py` with full argument control.

### Execution Command

```bash
python ./src/start_pipeline.py --topic "Research Topic" --output_file "output.jsonl" [additional_args]
```

### Argument Processing

The argument parsing system in `args.py` defines the complete CLI interface:

| Argument Category | Parameters | Purpose |
|-------------------|------------|---------|
| **Core Input** | `--topic`, `--description`, `--input_file` | Define research scope and input data |
| **Output Control** | `--output_file`, `--data_num`, `--output_each_block` | Control output generation and quantity |
| **Pipeline Config** | `--config_file`, `--parallel_num`, `--block_count` | Configure pipeline execution parameters |
| **Processing Mode** | `--digest_group_mode`, `--skeleton_group_size` | Control paper grouping and processing |
| **Advanced Options** | `--conv_layer`, `--top_k`, `--self_refine_count` | Fine-tune processing algorithms |

Sources: [LLMxMapReduce_V2/src/args.py:7-31]()

## Core Command Line Arguments

### Required Arguments

```bash
--output_file PATH          # Output file path (required)
```

### Input Specification Arguments

```bash
--topic STRING              # Research topic for survey generation
--description STRING         # Detailed topic description for retrieval
--input_file PATH           # Alternative input file path
--top_n INTEGER             # Number of top references to retrieve (default: 10)
```

### Pipeline Control Arguments

```bash
--config_file PATH          # Model configuration file (default: config/model_config.json)
--data_num INTEGER          # Number of data items to process
--parallel_num INTEGER      # Concurrent processing count (default: 1)
--block_count INTEGER       # Maximum iteration blocks (default: 0)
```

### Processing Configuration Arguments

```bash
--digest_group_mode STRING  # Paper grouping mode: "random" or "llm" (default: "llm")
--skeleton_group_size INT   # Digests per skeleton generation (default: 3)
```

### Advanced Algorithm Parameters

```bash
--conv_layer INTEGER        # Convolution layers for MCTS (default: 6)
--conv_kernel_width INT     # Convolution receptive field (default: 3)
--conv_result_num INT       # Suggestions per convolution layer (default: 10)
--top_k INTEGER            # Top suggestions retained in MCTS (default: 6)
--self_refine_count INT    # Self-refinement cycles (default: 3)
--self_refine_best_of INT  # Results per refinement cycle (default: 3)
```

Sources: [LLMxMapReduce_V2/src/args.py:7-31]()

## Environment Setup and Configuration

### Python Path Configuration

The shell script automatically configures the Python environment:

```bash
export PYTHONPATH=$(pwd):${PYTHONPATH}
```

This ensures the `src` directory and project modules are accessible during execution [LLMxMapReduce_V2/scripts/pipeline_start.sh:1]().

### Configuration File Integration

The CLI system integrates with `model_config.json` for LLM provider configuration:

```mermaid
graph TD
    CLI["Command Line Args"] --> ConfigFile["model_config.json"]
    ConfigFile --> RequestWrapper["RequestWrapper"]
    
    RequestWrapper --> OpenAIRequest["OpenAIRequest"]
    RequestWrapper --> GoogleRequest["GoogleRequest"] 
    RequestWrapper --> LocalRequest["LocalRequest"]
    
    CLI --> Pipeline["start_pipeline.py"]
    Pipeline --> ArgParser["parse_args()"]
    ArgParser --> ConfigPath["--config_file"]
    ConfigPath --> ConfigFile
```

**Configuration Integration with CLI Arguments**

Sources: [LLMxMapReduce_V2/scripts/pipeline_start.sh:13](), [LLMxMapReduce_V2/src/args.py:13]()

## Logging and Output Management

### Automatic Log Generation

The shell script creates timestamped logs for each execution:

```bash
log_dir="./output/log"
timestamp=$(date +%Y%m%d_%H%M%S)
log_file="${log_dir}/${timestamp}_$(basename "$output_file_path").log"
```

Log files capture both standard output and error streams using `tee` for real-time monitoring [LLMxMapReduce_V2/scripts/pipeline_start.sh:5-16]().

### Output File Structure

The CLI generates JSONL (JSON Lines) output files containing survey data structures. Each line represents a complete survey object with the following structure:

- Survey metadata and configuration
- Paper references and digests
- Generated content hierarchy
- Processing statistics and metrics

Sources: [LLMxMapReduce_V2/src/decode/decode_pipeline.py:158-163]()

## Usage Examples

### Basic Survey Generation

```bash
# Using shell script (recommended for simple use cases)
./scripts/pipeline_start.sh "Large Language Models in Natural Language Processing" "output/llm_survey.jsonl"

# Direct Python execution with custom configuration
python ./src/start_pipeline.py \
  --topic "Large Language Models in Natural Language Processing" \
  --output_file "output/llm_survey.jsonl" \
  --config_file "./config/custom_model_config.json" \
  --data_num 5 \
  --parallel_num 2
```

### Advanced Configuration

```bash
# High-quality survey with extensive refinement
python ./src/start_pipeline.py \
  --topic "Transformer Architectures" \
  --description "Comprehensive survey of transformer neural network architectures and applications" \
  --output_file "output/transformers_detailed.jsonl" \
  --top_n 20 \
  --digest_group_mode "llm" \
  --skeleton_group_size 5 \
  --self_refine_count 5 \
  --self_refine_best_of 5 \
  --block_count 3
```

### Testing and Development

```bash
# Quick test run with minimal processing
python ./src/start_pipeline.py \
  --topic "Test Topic" \
  --output_file "test_output.jsonl" \
  --data_num 1 \
  --block_count 1 \
  --parallel_num 1
```

Sources: [LLMxMapReduce_V2/scripts/pipeline_start.sh:10-16](), [LLMxMapReduce_V2/src/args.py:15-31]()

---

