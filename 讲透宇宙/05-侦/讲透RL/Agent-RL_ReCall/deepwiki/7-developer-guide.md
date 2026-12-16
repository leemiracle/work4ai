<!-- source: DeepWiki mcp.deepwiki.com · repo Agent-RL/ReCall · page 7 Developer Guide · fetched 2026-12-07 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

This guide provides practical instructions for developers working with the ReCall framework. It covers installation, configuration, service deployment, and system integration for training LLMs with tool reasoning capabilities. For detailed component documentation, see [System Architecture](#2), [Training Framework](#4), and [Evaluation System](#6).

## System Architecture Overview

ReCall is a comprehensive RL framework for training LLMs with tool reasoning capabilities. The system consists of distributed services, training infrastructure, and evaluation components.

### High-Level Architecture
```mermaid
graph TB
    subgraph "Core Services"
        sandbox["sandbox.py<br/>Tool Execution"]
        retriever["retriever_serving.py<br/>Wikipedia Search"]
        sglang["SGLang Server<br/>Model Serving"]
    end
    
    subgraph "Training Infrastructure"
        verl["verl Training Engine<br/>PPO + Megatron"]
        data_prep["prepare_musique_recall.py<br/>Data Preparation"]
        wandb["WandB Logging"]
    end
    
    subgraph "Inference System"
        recall_class["ReCall Class<br/>Tool Orchestration"]
        pipelines["Pipeline Implementations"]
    end
    
    subgraph "Evaluation Framework"
        flashrag["FlashRAG Integration"]
        llm_judge["llm_judge.py<br/>Automated Evaluation"]
    end
    
    data_prep --> verl
    sandbox <--> verl
    retriever <--> verl
    sglang <--> verl
    verl --> wandb
    
    sglang --> recall_class
    sandbox <--> recall_class
    retriever <--> recall_class
    recall_class --> pipelines
    
    pipelines --> flashrag
    flashrag --> llm_judge
```

### Service Communication Architecture
```mermaid
graph LR
    subgraph "Client Applications"
        train_script["train.sh"]
        inference_script["re_call_use_case.py"]
        eval_script["run_eval.py"]
    end
    
    subgraph "Service Layer"
        sandbox_service["sandbox.py<br/>:port"]
        retriever_service["retriever_serving.py<br/>:port"]
        sglang_service["sglang.launch_server<br/>:port"]
    end
    
    train_script -->|"HTTP API"| sandbox_service
    train_script -->|"HTTP API"| retriever_service
    inference_script -->|"HTTP API"| sglang_service
    inference_script -->|"HTTP API"| sandbox_service
    inference_script -->|"HTTP API"| retriever_service
    eval_script -->|"HTTP API"| sglang_service
    eval_script -->|"HTTP API"| sandbox_service
    eval_script -->|"HTTP API"| retriever_service
```

Sources: [README.md:57-77](), [scripts/serving/sandbox.py](), [scripts/serving/retriever_serving.py](), [scripts/train/train.sh](), [scripts/inference/re_call_use_case.py]()

## Installation and Environment Setup

### Prerequisites and Dependencies

ReCall requires Python 3.10 and specific versions of distributed training frameworks. The system integrates with multiple external services and libraries.

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | 3.10 | Base runtime environment |
| verl | 0.3.0 | Reinforcement learning framework |
| vllm | 0.8.4 | Model serving backend |
| SGLang | Latest | Efficient model inference |
| FlashRAG | Latest | Retrieval and evaluation |
| faiss-gpu | 1.8.0 | Vector similarity search |

### Installation Steps

1. **Environment Creation**
```bash
conda create -n re-call python==3.10
conda activate re-call
```

2. **Core Dependencies**
```bash
git clone https://github.com/Agent-RL/ReCall.git
cd ReCall
pip3 install -e .
pip3 install flash-attn --no-build-isolation
```

3. **Vector Search Support**
```bash
conda install -c pytorch -c nvidia faiss-gpu=1.8.0
```

### Data Preparation Workflow

The data preparation component processes raw datasets into training-ready formats with embedded tool schemas.

```mermaid
flowchart TB
    download["download_dataset.sh<br/>Dataset Fetching"]
    prepare["prepare_musique_recall.py<br/>Tool Schema Embedding"]
    
    subgraph "Raw Datasets"
        hotpot["hotpotqa"]
        wiki2["2wikimultihopqa"]
        musique["musique"]
        bamboogle["bamboogle"]
    end
    
    subgraph "Processed Data"
        train_data["train.parquet<br/>Tool-Augmented QA"]
        test_data["test.parquet<br/>Evaluation Data"]
    end
    
    download --> hotpot
    download --> wiki2
    download --> musique
    download --> bamboogle
    
    hotpot --> prepare
    wiki2 --> prepare
    musique --> prepare
    bamboogle --> prepare
    
    prepare --> train_data
    prepare --> test_data
```

Sources: [README.md:30-47](), [data/download_dataset.sh](), [data/prepare_musique_recall.py]()

## Service Configuration and Deployment

### Core Service Architecture

ReCall operates as a distributed system with three main services that must be configured and deployed before training or inference.

```mermaid
graph TB
    subgraph "Service Configuration"
        config_sandbox["sandbox.py<br/>--port {port}"]
        config_retriever["retriever_serving.py<br/>--config retriever_config.yaml<br/>--port {port}"]
        config_sglang["sglang.launch_server<br/>--model-path {path}<br/>--port {port}"]
    end
    
    subgraph "Service Dependencies"
        retriever_deps["retriever_config.yaml<br/>- retrieval_model_path<br/>- index_path<br/>- corpus_path<br/>- gpu_id"]
        sglang_deps["Model Checkpoints<br/>- Trained ReCall models<br/>- Base Qwen2.5 models"]
    end
    
    config_retriever --> retriever_deps
    config_sglang --> sglang_deps
```

### Sandbox Service Configuration

The sandbox service executes Python tool code in an isolated environment.

```bash
cd scripts/serving
python sandbox.py --port 8001
```

**Security Considerations**: The current implementation provides basic sandboxing. For production deployment, use a remote server to isolate potential security risks.

### Retriever Service Configuration

The retriever service provides Wikipedia search capabilities through FlashRAG integration.

1. **Configure Service Parameters**
```yaml
# scripts/serving/retriever_config.yaml
retrieval_model_path: "/path/to/retrieval/model"
index_path: "/path/to/wikipedia/index"
corpus_path: "/path/to/wikipedia/corpus"
gpu_id: [0, 1, 2, 3]
```

2. **Launch Retriever Service**
```bash
cd scripts/serving
python retriever_serving.py \
    --config retriever_config.yaml \
    --num_retriever 4 \
    --port 8002
```

### Model Serving Configuration

Model serving uses SGLang for efficient inference with the trained ReCall models.

```bash
python3 -m sglang.launch_server \
    --served-model-name recall-qwen-7b \
    --model-path /path/to/trained/model \
    --tp 2 \
    --context-length 8192 \
    --enable-metrics \
    --dtype bfloat16 \
    --host 0.0.0.0 \
    --port 8003 \
    --trust-remote-code \
    --disable-overlap \
    --disable-radix-cache
```

Sources: [README.md:57-77](), [README.md:115-129](), [scripts/serving/retriever_config.yaml]()

## Training Workflow

### Training Architecture and Components

ReCall training uses the verl framework with PPO reinforcement learning, integrating tool services for online interaction during training.

```mermaid
graph TB
    subgraph "Training Configuration"
        train_sh["train.sh<br/>Training Script"]
        train_config["Training Parameters<br/>--train_batch_size<br/>--ppo_mini_batch_size<br/>--actor_model_path<br/>--search_url<br/>--sandbox_url"]
    end
    
    subgraph "verl Training Engine"
        ppo_engine["PPO Algorithm<br/>Policy Updates"]
        megatron["Megatron Integration<br/>Distributed Training"]
        model_parallel["Model Parallelism<br/>TP/PP/DP"]
    end
    
    subgraph "Tool Services"
        sandbox_train["Sandbox Service<br/>Tool Execution"]
        retriever_train["Retriever Service<br/>Wikipedia Search"]
    end
    
    subgraph "Monitoring"
        wandb_log["WandB Logging<br/>Metrics Tracking"]
        checkpoints["Model Checkpoints<br/>Periodic Saving"]
    end
    
    train_sh --> train_config
    train_config --> ppo_engine
    ppo_engine --> megatron
    megatron --> model_parallel
    
    ppo_engine <--> sandbox_train
    ppo_engine <--> retriever_train
    
    ppo_engine --> wandb_log
    ppo_engine --> checkpoints
```

### Single-Node Training Setup

For development and testing, ReCall supports single-node training with reduced batch sizes.

```bash
cd scripts/train
bash train.sh \
    --train_batch_size 8 \
    --ppo_mini_batch_size 4 \
    --use_re_call True \
    --prompt_template_name re_call_template_sys \
    --actor_model_path /path/to/qwen2.5-7b-instruct \
    --search_url http://localhost:8002 \
    --sandbox_url http://localhost:8001 \
    --project_name recall-dev \
    --experiment_name single-node-test \
    --nnodes 1 \
    --n_gpus_per_node 4 \
    --save_freq 5 \
    --test_freq 5 \
    --total_epochs 2 \
    --wandb_api_key your-api-key \
    --save_path /path/to/checkpoints \
    --train_files "['train1.parquet', 'train2.parquet']" \
    --test_files "['test1.parquet', 'test2.parquet']"
```

### Multi-Node Training Configuration

For production training, ReCall supports distributed multi-node training with advanced parallelism strategies.

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `--nnodes` | Number of compute nodes | 4-8 |
| `--n_gpus_per_node` | GPUs per node | 8 |
| `--train_batch_size` | Global batch size | 256 |
| `--ppo_mini_batch_size` | Mini-batch for PPO | 32 |
| `--tensor_parallel_size` | Tensor parallelism degree | 2-4 |
| `--pipeline_parallel_size` | Pipeline parallelism degree | 2-4 |

Sources: [README.md:79-111](), [scripts/train/train.sh](), [scripts/train/train_multi_node.sh]()

## Inference Workflow

### ReCall Inference Architecture

The ReCall inference system orchestrates tool execution through a unified wrapper class that manages model generation and tool interaction.

```mermaid
graph TB
    subgraph "Inference Components"
        recall_wrapper["ReCall Class<br/>src/re_call/inference/re_call.py"]
        pipeline_impl["Pipeline Implementations<br/>ReCallPipeline"]
    end
    
    subgraph "Service Integration"
        sglang_infer["SGLang Server<br/>Model Generation"]
        sandbox_infer["Sandbox Service<br/>Tool Execution"]
        retriever_infer["Retriever Service<br/>Wikipedia Search"]
    end
    
    subgraph "Tool Orchestration"
        tool_call["Tool Call Generation"]
        tool_exec["Tool Execution"]
        response_gen["Response Generation"]
    end
    
    recall_wrapper --> pipeline_impl
    recall_wrapper --> sglang_infer
    recall_wrapper --> sandbox_infer
    recall_wrapper --> retriever_infer
    
    sglang_infer --> tool_call
    tool_call --> tool_exec
    tool_exec --> sandbox_infer
    tool_exec --> retriever_infer
    tool_exec --> response_gen
    response_gen --> sglang_infer
```

### Using the ReCall Class

The `ReCall` class provides a simple interface for tool-augmented inference.

```python
from re_call.inference.re_call import ReCall

# Initialize ReCall instance
recall = ReCall(
    model_url="http://localhost:8003",
    sandbox_url="http://localhost:8001",
    search_url="http://localhost:8002"
)

# Run inference
result = recall.run(
    question="What is the capital of the country where the Eiffel Tower is located?",
    max_turns=5
)
```

### Inference Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model_url` | SGLang server endpoint | Required |
| `sandbox_url` | Sandbox service endpoint | Required |
| `search_url` | Retriever service endpoint | Optional |
| `max_turns` | Maximum reasoning steps | 10 |
| `temperature` | Generation temperature | 0.7 |
| `max_tokens` | Maximum tokens per generation | 2048 |

Sources: [README.md:112-113](), [src/re_call/inference/re_call.py](), [scripts/inference/re_call_use_case.py]()

## Evaluation Workflow

### Evaluation System Architecture

The evaluation system integrates FlashRAG benchmarking with LLM judge assessment for comprehensive model evaluation.

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        run_eval["run_eval.py<br/>Evaluation Script"]
        eval_config["eval_config.yaml<br/>Configuration"]
        flashrag_eval["FlashRAG Integration<br/>Multi-hop QA Benchmarks"]
    end
    
    subgraph "LLM Judge System"
        llm_judge["llm_judge.py<br/>Automated Assessment"]
        judge_utils["utils.py<br/>Parallel Execution"]
        retry_logic["retry() Decorator<br/>Error Handling"]
    end
    
    subgraph "Evaluation Data"
        datasets["Evaluation Datasets<br/>hotpotqa, 2wikimultihopqa<br/>musique, bamboogle"]
        intermediate["intermediate_data.json<br/>Model Predictions"]
    end
    
    subgraph "Results"
        judge_results["llm_judge.jsonl<br/>Detailed Judgments"]
        metrics["llm_judge_metric.txt<br/>Summary Statistics"]
    end
    
    run_eval --> eval_config
    run_eval --> flashrag_eval
    flashrag_eval --> datasets
    flashrag_eval --> intermediate
    
    intermediate --> llm_judge
    llm_judge --> judge_utils
    judge_utils --> retry_logic
    
    llm_judge --> judge_results
    judge_results --> metrics
```

### Running Multi-hop QA Evaluation

The evaluation system supports multiple benchmark datasets through the FlashRAG framework.

```bash
cd scripts/evaluation
python run_eval.py \
    --config_path eval_config.yaml \
    --method_name re-call \
    --data_dir /path/to/evaluation/data \
    --dataset_name bamboogle \
    --split test \
    --save_dir /path/to/results \
    --save_note re-call_qwen7b_ins \
    --sgl_remote_url http://localhost:8003 \
    --remote_retriever_url http://localhost:8002 \
    --generator_model /path/to/model \
    --sandbox_url http://localhost:8001
```

### LLM Judge Configuration

The LLM judge system provides automated evaluation using external language models.

```mermaid
graph LR
    subgraph "Input Processing"
        input_data["intermediate_data.json<br/>Model Predictions"]
        read_lines["read_lines()<br/>Data Loading"]
    end
    
    subgraph "Judge Execution"
        run_judge["run_judge()<br/>Evaluation Logic"]
        retry_wrapper["@retry(max=5)<br/>Fault Tolerance"]
        openai_api["OpenAI API<br/>Judge Model"]
    end
    
    subgraph "Parallel Processing"
        thread_pool["ThreadPoolExecutor<br/>Concurrent Evaluation"]
        execute_func["execute()<br/>Batch Processing"]
    end
    
    subgraph "Output Generation"
        judge_output["llm_judge.jsonl<br/>Detailed Results"]
        metric_calc["cal_llm_judge_metric()<br/>Statistics"]
        final_metrics["llm_judge_metric.txt<br/>Final Scores"]
    end
    
    input_data --> read_lines
    read_lines --> run_judge
    run_judge --> retry_wrapper
    retry_wrapper --> openai_api
    
    run_judge --> thread_pool
    thread_pool --> execute_func
    execute_func --> judge_output
    judge_output --> metric_calc
    metric_calc --> final_metrics
```

### Evaluation Configuration Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--model_name` | LLM judge model | gpt-4o-mini |
| `--base_url` | Judge model API endpoint | https://api.openai.com/v1 |
| `--api_key` | Authentication key | your-api-key |
| `--max_workers` | Parallel evaluation threads | 10 |
| `--dataset_name` | Benchmark dataset | bamboogle |
| `--method_name` | Evaluation method | re-call |

Sources: [README.md:132-156](), [scripts/evaluation/run_eval.py](), [scripts/evaluation/llm_judge.py:34-94](), [scripts/evaluation/utils.py:10-26]()

## Troubleshooting and Best Practices

### Common Configuration Issues

#### Service Connectivity Problems

**Symptom**: Training or inference fails with connection errors to services.

**Diagnosis**: Check service status and network connectivity.

```bash
# Check service status
curl http://localhost:8001/health  # Sandbox service
curl http://localhost:8002/health  # Retriever service
curl http://localhost:8003/health  # SGLang service
```

**Solution**: Verify service URLs in configuration files and ensure services are running on correct ports.

#### Memory and Resource Management

**Symptom**: Out of memory errors during training or inference.

**Diagnosis**: Monitor GPU memory usage and adjust parallelism settings.

| Issue | Solution | Configuration |
|-------|----------|---------------|
| GPU OOM during training | Reduce batch size | `--train_batch_size 4` |
| Model loading fails | Increase tensor parallelism | `--tensor_parallel_size 4` |
| Slow inference | Optimize context length | `--context-length 4096` |

#### Data Format Issues

**Symptom**: Training fails with data parsing errors.

**Diagnosis**: Verify data format matches expected schema.

```python
# Expected training data format
{
    "question": "string",
    "golden_answers": ["string"],
    "environment": "string",  # Tool definitions
    "trajectory": "string"    # Expected reasoning trace
}
```

### Performance Optimization

#### Distributed Training Configuration

```mermaid
graph TB
    subgraph "Optimization Strategies"
        tp["Tensor Parallelism<br/>--tensor_parallel_size 2-4"]
        pp["Pipeline Parallelism<br/>--pipeline_parallel_size 2-4"]
        dp["Data Parallelism<br/>--data_parallel_size nodes"]
    end
    
    subgraph "Resource Allocation"
        gpu_mem["GPU Memory<br/>Monitor usage"]
        network["Network Bandwidth<br/>Inter-node communication"]
        storage["Storage I/O<br/>Checkpoint saving"]
    end
    
    subgraph "Performance Metrics"
        throughput["Training Throughput<br/>samples/second"]
        convergence["Model Convergence<br/>Loss curves"]
        efficiency["Resource Efficiency<br/>GPU utilization"]
    end
    
    tp --> gpu_mem
    pp --> network
    dp --> storage
    
    gpu_mem --> throughput
    network --> convergence
    storage --> efficiency
```

#### Service Deployment Best Practices

1. **Sandbox Security**: Deploy sandbox service on isolated machines
2. **Retriever Scaling**: Use multiple retriever instances for high throughput
3. **Model Serving**: Configure appropriate tensor parallelism for model size
4. **Monitoring**: Enable metrics collection and monitoring dashboards

### Development Workflow

#### Recommended Development Cycle

1. **Local Setup**: Start with single-node training for development
2. **Service Testing**: Verify all services are working with small examples
3. **Data Validation**: Test data preparation pipeline with sample datasets
4. **Gradual Scaling**: Incrementally increase batch sizes and parallelism
5. **Performance Tuning**: Optimize configurations based on resource constraints

#### Debugging Tools

| Tool | Purpose | Usage |
|------|---------|-------|
| WandB | Training monitoring | `--wandb_api_key` in training |
| Service logs | Error diagnosis | Check service output logs |
| Resource monitors | Performance analysis | `nvidia-smi`, `htop` |
| Data inspection | Format validation | Verify parquet file contents |

Sources: [src/verl/models/README.md:20-34](), [scripts/train/train.sh](), [scripts/serving/sandbox.py](), [scripts/serving/retriever_serving.py]()

## Integration Utilities

The system provides several utilities that facilitate smooth integration between components:

### Parallel Execution

The `execute()` function in `utils.py` enables parallel processing of tasks, integrating threading with error handling:

```python
# Integration pattern for parallel execution
execute(run_judge, lines, args.output_path, args.max_workers, logger)
```

This function creates a thread pool, manages the execution of functions across multiple workers, and handles result collection and error reporting.

Sources: [scripts/evaluation/utils.py:10-26](), [scripts/evaluation/llm_judge.py:92]()

### Error Handling and Retries

The `retry()` decorator integrates robust error handling into the workflow:

```python
@retry(max=5, sleep=1, logger=logger)
def run_judge(line):
    # Function implementation
```

This decorator automatically retries failed operations, helping maintain system resilience during integration points that might be prone to failure (like API calls).

Sources: [scripts/evaluation/utils.py:28-42](), [scripts/evaluation/llm_judge.py:63]()

### Logging Integration

The logger initialization function (`init_logger()`) integrates consistent logging across components:

```python
logger = init_logger(args.log_path, LOG_NAME)
```

This ensures that all components can log events in a uniform format, facilitating debugging and monitoring of the integrated system.

Sources: [scripts/evaluation/utils.py:44-54](), [scripts/evaluation/llm_judge.py:138]()

## Integration Configuration

Integration between components is typically configured through command-line arguments to the `llm_judge.py` script:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| --input_dir | Directory with model output | Required |
| --model_name | LLM judge model identifier | gpt-4o-mini |
| --base_url | Base URL for OpenAI API | base-url-of-judge-llm |
| --api_key | API key for authentication | api-key-of-judge-llm |
| --log_path | Log file location | llm_judge.log |
| --max_workers | Thread pool size | 10 |

The script automatically derives output paths from the input directory:
- `args.output_path = os.path.join(args.input_dir, 'llm_judge.jsonl')`
- `args.metric_path = os.path.join(args.input_dir, 'llm_judge_metric.txt')`

Sources: [scripts/evaluation/llm_judge.py:97-136]()

## Integration Best Practices

When integrating ReCall components, follow these best practices:

1. **Standardized Data Formats**: Ensure question-answer formats conform to expected structure
2. **Parallel Processing Control**: Adjust thread count based on available resources and API rate limits
3. **Error Handling**: Implement appropriate retry logic for external API calls
4. **Model Parallelism Strategy**: Choose appropriate parallelism techniques based on hardware and performance requirements
5. **Consistent Logging**: Use the provided logging infrastructure for debugging integration issues

By following these integration patterns, you can effectively combine data management, model infrastructure, and evaluation systems into a cohesive workflow.

Sources: [scripts/evaluation/llm_judge.py](), [scripts/evaluation/utils.py](), [src/verl/models/README.md]()

---

