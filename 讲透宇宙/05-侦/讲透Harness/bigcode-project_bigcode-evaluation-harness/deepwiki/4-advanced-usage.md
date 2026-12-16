<!-- source: DeepWiki mcp.deepwiki.com · repo bigcode-project/bigcode-evaluation-harness · page 4 Advanced Usage · fetched 2026-11-13 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bigcode_eval/tasks/humanevalplus.py](bigcode_eval/tasks/humanevalplus.py)
- [bigcode_eval/tasks/mbppplus.py](bigcode_eval/tasks/mbppplus.py)
- [bigcode_eval/tasks/santacoder_fim.py](bigcode_eval/tasks/santacoder_fim.py)
- [docs/README.md](docs/README.md)
- [main.py](main.py)

</details>



This document provides guidance on advanced usage patterns for the BigCode Evaluation Harness, intended for users who are already familiar with basic operations. The section covers sophisticated model configuration options, advanced evaluation workflows, performance optimization techniques, and other advanced features for extending the harness's functionality.

For basic installation and quick start information, see [Installation and Setup](#1.1) and [Quick Start Guide](#1.2).

## Advanced Model Configuration

The evaluation harness provides several advanced options for configuring models based on your hardware capabilities and evaluation needs.

### Precision Control

You can control the precision of loaded models to optimize memory usage and inference speed:

```bash
# Load model in FP16 precision
--precision fp16

# Load model in BF16 precision (requires hardware support)
--precision bf16

# Default is FP32
--precision fp32
```

Sources: [main.py:98-101](), [main.py:282-284]()

### Quantization Options

For large models that won't fit in your GPU memory at full precision, quantization options are available:

```bash
# Load model in 8-bit quantization
--load_in_8bit

# Load model in 4-bit quantization
--load_in_4bit
```

These options require the `bitsandbytes` library to be installed.

Sources: [main.py:103-111](), [main.py:273-280]()

### Memory Management

Advanced memory management options allow you to optimize GPU utilization:

```bash
# Specify maximum memory per GPU (e.g. "20GiB")
--max_memory_per_gpu 20GiB

# Automatically manage memory allocation
--max_memory_per_gpu auto
```

Sources: [main.py:203-207](), [main.py:285-294]()

### PEFT Model Support

The harness supports Parameter-Efficient Fine-Tuning (PEFT) models through the PEFT adapter integration:

```bash
# Base model path
--model llama-7b

# PEFT adapter path
--peft_model lora-adapter-for-codegen
```

When using this option, the PEFT adapter will be loaded on top of the base model, and the weights will be merged for inference.

Sources: [main.py:53-57](), [main.py:313-319]()

### Model Configuration Decision Tree

```mermaid
flowchart TD
    Start["Model Loading Decision"] --> Q1{"GPU Memory\nConstraints?"}
    Q1 -->|"Limited (< 24GB)"| Q2{"Very Large\nModel?"}
    Q1 -->|"Sufficient (≥ 24GB)"| FullPrec["Use Full Precision\n--precision fp32"]
    
    Q2 -->|"Yes (>= 70B params)"| Q3{"8-bit Support\nAvailable?"}
    Q2 -->|"No (< 70B params)"| HalfPrec["Use Half Precision\n--precision fp16/bf16"]
    
    Q3 -->|"Yes"| Quant8["Use 8-bit Quantization\n--load_in_8bit"]
    Q3 -->|"No"| Quant4["Use 4-bit Quantization\n--load_in_4bit"]
    
    HalfPrec --> Q4{"Multiple GPUs?"}
    Q4 -->|"Yes"| MemMgmt["Use Memory Management\n--max_memory_per_gpu auto"]
    Q4 -->|"No"| Basic["Standard Configuration"]
    
    FullPrec --> PEFT{"Using PEFT\nAdapter?"}
    PEFT -->|"Yes"| PEFTConfig["Add PEFT Model\n--peft_model path/to/adapter"]
    PEFT -->|"No"| Standard["Standard Configuration"]
```

Sources: [main.py:256-320]()

## Advanced Evaluation Workflows

The evaluation harness supports three distinct workflows depending on your needs:

1. **Combined Generation and Evaluation**: Generate code and evaluate in a single run
2. **Generation-Only**: Generate code without evaluation (useful for security or distributed processing)
3. **Evaluation-Only**: Evaluate pre-generated code (useful for comparing multiple evaluation methods)

### Workflow Diagram

```mermaid
flowchart TD
    Start["Start"] --> Q1{"Workflow Type?"}
    Q1 -->|"Generate & Evaluate"| GenEval["Combined Workflow"]
    Q1 -->|"Generate Only"| GenOnly["Generation-Only Workflow"]
    Q1 -->|"Evaluate Only"| EvalOnly["Evaluation-Only Workflow"]
    
    GenEval --> LoadModel["Load Model\n& Tokenizer"]
    GenEval --> Generate["Generate Solutions"]
    GenEval --> Execute["Execute & Evaluate\n--allow_code_execution"]
    GenEval --> Results["Save Results\n--metric_output_path"]
    
    GenOnly --> LoadModel2["Load Model\n& Tokenizer"]
    GenOnly --> Generate2["Generate Solutions\n--generation_only"]
    GenOnly --> SaveGen["Save Generations\n--save_generations\n--save_generations_path"]
    
    EvalOnly --> LoadGen["Load Pre-generated Solutions\n--load_generations_path"]
    EvalOnly --> Execute2["Execute & Evaluate\n--allow_code_execution"]
    EvalOnly --> Results2["Save Results\n--metric_output_path"]
    
    Execute -->|"Optional"| Docker["Run in Docker\nfor Security"]
    Execute2 -->|"Optional"| Docker
```

Sources: [main.py:246-254](), [README.md:82-129]()

### Generation-Only Mode

Use generation-only mode when you want to generate code solutions without execution, particularly useful for:
- Separating generation from execution for security reasons
- Distributing the workload (generate on GPU machines, evaluate on CPU machines)
- Creating intermediate solution files to be evaluated later

```bash
# Generation-only workflow
accelerate launch main.py \
  --model bigcode/santacoder \
  --tasks humaneval \
  --temperature 0.2 \
  --n_samples 200 \
  --batch_size 20 \
  --generation_only \
  --save_generations \
  --save_generations_path generations_humaneval.json
```

Sources: [main.py:146-149](), [main.py:382-396](), [README.md:115-120]()

### Evaluation-Only Mode

Use evaluation-only mode when you have pre-generated solutions and want to evaluate them, particularly useful for:
- Evaluating solutions generated by different models
- Evaluating in a secure environment (e.g., Docker container)
- Comparing different evaluation metrics on the same generations

```bash
# Evaluation-only workflow
accelerate launch main.py \
  --model bigcode/santacoder \  # Model name used for documentation only
  --tasks humaneval \
  --n_samples 200 \
  --allow_code_execution \
  --load_generations_path generations_humaneval.json
```

Sources: [main.py:152-155](), [main.py:247-253](), [README.md:122-129]()

### Intermediate Files and Checkpointing

For long-running evaluations, you can save intermediate generation results:

```bash
# Save intermediate generations every 5 tasks
--save_every_k_tasks 5

# Load intermediate generations to continue from a checkpoint
--load_generations_intermediate_paths path1.json path2.json
```

Sources: [main.py:130-134](), [main.py:174-178](), [main.py:375-381]()

## Docker-Based Secure Evaluation

For securely evaluating generated code (especially from untrusted models), the harness provides Docker containers.

```mermaid
flowchart TD
    Start["Start Evaluation Process"] --> Q1{"Execution Security\nRequirements?"}
    Q1 -->|"Standard Security"| Direct["Direct Execution\n--allow_code_execution"]
    Q1 -->|"Enhanced Security"| Docker["Docker-based Execution"]
    
    Docker --> Q2{"Evaluation Type?"}
    Q2 -->|"General Tasks"| BasicDocker["Basic Docker Container\nghcr.io/bigcode-project/evaluation-harness"]
    Q2 -->|"MultiPL-E Tasks"| MultipleDocker["MultiPL-E Docker Container\nghcr.io/bigcode-project/evaluation-harness-multiple"]
    
    BasicDocker --> DockerRun["Run Docker Container\nwith Mounted Generations"]
    MultipleDocker --> DockerRun
    
    DockerRun --> Results["Process Evaluation Results"]
```

Sources: [README.md:132-188]()

### Using Pre-built Docker Containers

```bash
# Pull and run the basic Docker container
docker pull ghcr.io/bigcode-project/evaluation-harness
docker tag ghcr.io/bigcode-project/evaluation-harness evaluation-harness

# For MultiPL-E tasks (supports multiple programming languages)
docker pull ghcr.io/bigcode-project/evaluation-harness-multiple
docker tag ghcr.io/bigcode-project/evaluation-harness-multiple evaluation-harness-multiple
```

### Running Evaluation in Docker

```bash
# Run evaluation in Docker with mounted generations file
docker run -v $(pwd)/generations.json:/app/generations.json:ro -it evaluation-harness python3 main.py \
  --model bigcode/santacoder \
  --tasks humaneval \
  --load_generations_path /app/generations.json \
  --allow_code_execution \
  --n_samples 200
```

Sources: [README.md:179-188]()

## Task-Specific Advanced Configurations

Many tasks support specialized configurations for advanced use cases.

### HumanEvalPack Advanced Configuration

HumanEvalPack supports multiple prompting strategies through the `--prompt` flag:

| Prompt Style | Description |
|--------------|-------------|
| `continue`   | Original HumanEval style prompt (function signature only) |
| `instruct`   | Intuitive instruction to guide the model |
| `octocoder`  | Prompt format optimized for OctoCoder models |
| `wizardcoder` | Prompt format optimized for WizardCoder models |
| `instructcodet5p` | Prompt format for InstructCodeT5+ models |

Sources: [docs/README.md:70-75]()

### MBPP+ Configuration with Original Tests

For MBPP+, you can use the original MBPP tests instead of the enhanced test suite:

```bash
# Use original MBPP tests with MBPP+ dataset
MBPPPLUS_USE_MBPP_TESTS=1 accelerate launch main.py \
  --tasks mbppplus \
  --allow_code_execution \
  --load_generations_path generations_mbppplus.json
```

Sources: [docs/README.md:230-238](), [bigcode_eval/tasks/mbppplus.py:46-54]()

### FIM Task Configuration

For Fill-in-the-Middle (FIM) tasks, you can choose between two token formats:

| Task Name | FIM Tokens |
|-----------|------------|
| `starcoder_fim` | `<fim_prefix>`, `<fim_middle>`, `<fim_suffix>` |
| `santacoder_fim` | `<fim-prefix>`, `<fim-middle>`, `<fim-suffix>` |

Choose the appropriate task based on the model's pre-training format.

Sources: [bigcode_eval/tasks/santacoder_fim.py:24-27](), [bigcode_eval/tasks/santacoder_fim.py:54-135](), [docs/README.md:455-457]()

## Custom Task Creation

The evaluation harness can be extended with custom tasks by creating a new task class that inherits from the `Task` base class.

```mermaid
classDiagram
    class Task {
        +DATASET_PATH: str
        +DATASET_NAME: str
        +__init__(stop_words, requires_execution)
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }
    
    Task <|-- HumanEval
    Task <|-- MBPP
    Task <|-- MultiPLE
    Task <|-- SantaCoderFIM
    Task <|-- CustomTask
    
    class CustomTask {
        +DATASET_PATH: str
        +get_dataset()
        +get_prompt(doc)
        +get_reference(doc)
        +postprocess_generation(generation, idx)
        +process_results(generations, references)
    }
    
    note for CustomTask "Implement these methods\nto create a custom task"
```

Sources: [bigcode_eval/tasks/santacoder_fim.py:54-135](), [bigcode_eval/tasks/mbppplus.py:29-74](), [bigcode_eval/tasks/humanevalplus.py:25-57]()

### Required Methods for Custom Tasks

To create a custom task, you must implement the following methods:

1. `get_dataset()`: Returns the dataset for the task
2. `get_prompt(doc)`: Builds the prompt for the model to generate from
3. `get_reference(doc)`: Builds the reference solution
4. `postprocess_generation(generation, idx)`: Post-processes model generations
5. `process_results(generations, references)`: Processes results and computes metrics

For more detailed instructions on creating custom tasks, see [Custom Task Creation](#4.3).

Sources: [bigcode_eval/tasks/santacoder_fim.py:73-118]()

## Advanced Performance Optimization

### Multi-GPU Configuration

The harness uses `accelerate` to distribute workloads across multiple GPUs:

```bash
# Configure accelerate for multi-GPU execution
accelerate config

# Run with multiple GPUs
accelerate launch main.py [arguments]
```

For optimal performance with multiple GPUs:

1. Set batch size proportional to the number of GPUs
2. Use precision control (fp16/bf16) to save memory
3. Consider generation-only mode on GPU machines and evaluation-only on CPU machines

Sources: [main.py:242-244](), [README.md:73-79]()

### Batch Size Optimization

Optimizing batch size is critical for performance:

```bash
# Increase batch size for faster generation
--batch_size 20

# Ensure batch_size <= n_samples
# For example, with n_samples=200, batch_size can be up to 200
```

Sources: [main.py:84-89](), [main.py:118-122](), [README.md:22-23]()

### Stop Word Configuration

Configure custom stop words to control when generation should terminate:

```bash
# Example: In SantaCoderFIM task
stop_words = ["<|endoftext|>", "<|filename|>"]
```

This is particularly important for efficiency in code generation tasks to prevent models from generating beyond the required solution.

Sources: [bigcode_eval/tasks/santacoder_fim.py:62-63](), [bigcode_eval/tasks/santacoder_fim.py:128-129]()

## Conclusion

This document covered advanced usage patterns for the BigCode Evaluation Harness, including advanced model configuration, evaluation workflows, Docker-based secure evaluation, task-specific configurations, custom task creation, and performance optimization. These advanced features allow you to tailor the evaluation process to your specific needs and hardware capabilities.

For more specific information about individual tasks and benchmarks, see [Supported Tasks](#3).

---

