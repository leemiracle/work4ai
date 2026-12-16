<!-- source: DeepWiki mcp.deepwiki.com · repo WangJingyao07/Awesome-GRPO · page 3 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/README.md](CODE/README.md)
- [CODE/configs/__pycache__/config_grpo.cpython-310.pyc](CODE/configs/__pycache__/config_grpo.cpython-310.pyc)
- [CODE/train.py](CODE/train.py)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



This document describes the overall system architecture of Awesome-GRPO, including the distributed training setup, process separation strategy, and data flow between components. For specific details about the training loop implementation, see [Training Pipeline](#3.1). For generation worker internals, see [Generation Worker](#3.2). For the reference server HTTP API, see [Reference Server and Batch Processing](#3.3).

## Purpose and Scope

Awesome-GRPO implements a **distributed, multi-process architecture** that separates concerns between policy training, sample generation, and reference log probability computation. This separation enables:

- **Concurrent execution**: Generation and training run in parallel without blocking each other
- **Efficient resource utilization**: vLLM inference on dedicated GPU(s) while DeepSpeed training uses remaining GPUs
- **Algorithm modularity**: Pluggable algorithm variants without modifying core infrastructure
- **Scalability**: Distributed training across multiple GPUs using DeepSpeed ZeRO optimization

The architecture consists of three independent processes communicating via HTTP and multiprocessing queues.

**Sources**: [README.md:1-75](), [CODE/README.md:1-40]()

---

## System Components Overview

The Awesome-GRPO system is organized into three primary execution units, each running on dedicated GPU resources:

| Component | Primary File | GPU Allocation | Purpose | Runtime |
|-----------|--------------|----------------|---------|---------|
| **Training Process** | `train.py` | GPUs 2-6 (configurable via `CUDA_VISIBLE_DEVICES`) | Policy optimization using DeepSpeed distributed training | Main process (until completion) |
| **Generation Worker** | `algorithms/{algo}.py::gen_worker()` | GPU 1 (set by `gen_device` config) | Sample generation using vLLM inference engine | Subprocess spawned by training process |
| **Reference Server** | `ref_client.py` | GPU 7 (dedicated) | Compute reference log probabilities and manage batch queue | Independent process (must start first) |

The training process acts as the orchestrator, dynamically loading algorithm implementations via Python's `importlib` based on the `--algo` command-line flag. Each algorithm module must provide both an `Algorithm` class (with `step` method for training) and a `gen_worker` function (for sample generation).

**Sources**: [CODE/train.py:1-179](), [README.md:105-112]()

---

## Process Architecture

```mermaid
graph TB
    subgraph "User Execution"
        UserCmd1["CUDA_VISIBLE_DEVICES=7 python ref_client.py"]
        UserCmd2["CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo VARIANT"]
    end
    
    subgraph "Independent Process: ref_client.py (GPU 7)"
        RefServer["ref_client.py"]
        RefModel["AutoModelForCausalLM<br/>(reference model)"]
        BottleApp["Bottle HTTP Server<br/>localhost:59875"]
        BatchQueue["Queue: /upload → /get<br/>(FIFO batch storage)"]
        BatchConsumer["batch_consumer thread<br/>(compute ref logprobs)"]
        
        RefServer --> RefModel
        RefServer --> BottleApp
        RefServer --> BatchQueue
        RefServer --> BatchConsumer
    end
    
    subgraph "Main Process: train.py (GPUs 2-6)"
        TrainScript["train.py::main()"]
        ArgParser["argparse<br/>--algo flag"]
        DynamicLoader["importlib.import_module"]
        AlgoModule["algorithms.{algo}.py<br/>Algorithm class"]
        ConfigModule["configs.config_{algo}.py<br/>Config dataclass"]
        DeepSpeedEngine["deepspeed.initialize()<br/>ZeRO-2/3 distributed"]
        TrainingLoop["Training loop:<br/>get_batch() → algo.step() → backward()"]
        MPQueue["mp.Queue()<br/>(state_dict updates)"]
        
        TrainScript --> ArgParser
        ArgParser --> DynamicLoader
        DynamicLoader --> AlgoModule
        DynamicLoader --> ConfigModule
        TrainScript --> DeepSpeedEngine
        TrainScript --> TrainingLoop
        TrainScript --> MPQueue
    end
    
    subgraph "Subprocess: gen_worker (GPU 1)"
        GenWorkerFunc["gen_worker(Q, model_path, ...)"]
        VLLMEngine["vLLM.LLM(model_path)<br/>SamplingParams"]
        DatasetLoader["MsDataset.load('gsm8k')"]
        RewardCalc["reward_correct + reward_format"]
        AdvStd["standardize advantages<br/>(mean=0, std=1)"]
        
        GenWorkerFunc --> VLLMEngine
        GenWorkerFunc --> DatasetLoader
        GenWorkerFunc --> RewardCalc
        RewardCalc --> AdvStd
    end
    
    UserCmd1 -.->|"Start first"| RefServer
    UserCmd2 -.->|"Start after ref server"| TrainScript
    
    TrainScript -->|"mp.Process.start()"| GenWorkerFunc
    
    GenWorkerFunc -->|"POST /upload<br/>{inputs, rewards, refs}"| BottleApp
    BottleApp --> BatchQueue
    BatchQueue --> BatchConsumer
    
    TrainingLoop -->|"GET /get<br/>requests.get()"| BottleApp
    BottleApp -->|"batch data"| TrainingLoop
    
    TrainScript -->|"Q.put(state_dict)<br/>every gen_update_steps"| MPQueue
    MPQueue -->|"Q.get(timeout=1)"| GenWorkerFunc
    GenWorkerFunc -->|"model.load_state_dict()"| VLLMEngine
    
    BatchConsumer -->|"compute ref_logprobs"| RefModel
    RefModel -->|"return batch with refs"| BatchQueue
```

**Diagram: Three-Process Architecture with Code Entities**

This diagram maps the three independent execution units to their implementing files and key code constructs. The architecture follows a producer-consumer pattern where:

1. **ref_client.py** runs as a standalone HTTP server on GPU 7, exposing `/upload` and `/get` endpoints via the Bottle framework
2. **train.py::main()** orchestrates the training process, spawning a generation subprocess and repeatedly fetching batches via HTTP
3. **gen_worker()** function (defined in each algorithm module) runs in a subprocess, generating samples with vLLM and uploading to the reference server

**Sources**: [CODE/train.py:39-98](), [CODE/README.md:1-10]()

---

## Communication Mechanisms

The system uses two distinct communication channels:

### 1. HTTP Communication (Training ↔ Reference Server)

The reference server (`ref_client.py`) exposes a Bottle HTTP API on `localhost:59875`:

| Endpoint | Method | Producer | Consumer | Payload | Purpose |
|----------|--------|----------|----------|---------|---------|
| `/upload` | POST | `gen_worker` | `ref_client.py` | `{plen, merged_ids, rewards, gen_logps}` | Upload generated samples with rewards |
| `/get` | GET | `train.py` | Training loop | Returns batch dict or `b'empty'` | Fetch next training batch with reference logprobs |

The communication flow uses custom serialization helpers:

- **Serialization**: `tensor_to_bytes()`, `make_bytes_list()` convert PyTorch tensors to byte arrays
- **Deserialization**: `bytes_to_tensor()`, `bytes_list_to_list()` reconstruct tensors on the receiving end

These functions are defined in `ref_client.py` and imported by `train.py` for protocol compatibility.

**Sources**: [CODE/train.py:16-35](), [CODE/README.md:8-9]()

### 2. Multiprocessing Queue (Training ↔ Generation Worker)

The training process creates a `multiprocessing.Queue` to push model weight updates to the generation worker:

```python
# CODE/train.py:88-89
mp.set_start_method('spawn', force=True)
Q = mp.Queue()
```

Periodically (every `gen_update_steps`), rank 0 sends the latest policy weights:

```python
# CODE/train.py:154-161
if step % cfg.gen_update_steps == 0:
    if dist.get_rank() == 0:
        state_dict = engine.module.state_dict()
        Q.put(state_dict)
```

The generation worker receives and applies these updates:

```python
# Implemented in each algorithms/{algo}.py::gen_worker()
while not Q.empty():
    state_dict = Q.get(timeout=1)
    model.load_state_dict(state_dict)
```

This ensures the generation policy stays synchronized with the training policy, enabling **on-policy learning**.

**Sources**: [CODE/train.py:86-98](), [CODE/train.py:154-161]()

---

## Data Flow Architecture

```mermaid
sequenceDiagram
    participant User
    participant RefServer as "ref_client.py<br/>(GPU 7)"
    participant TrainMain as "train.py::main()<br/>(rank 0, GPU 2)"
    participant DeepSpeed as "DeepSpeed Engine<br/>(GPUs 2-6)"
    participant GenWorker as "gen_worker subprocess<br/>(GPU 1)"
    participant VLLM as "vLLM.LLM<br/>(inference)"
    participant Dataset as "GSM8K<br/>MsDataset"
    
    User->>RefServer: Start: CUDA_VISIBLE_DEVICES=7 python ref_client.py
    activate RefServer
    RefServer->>RefServer: Load reference model<br/>Start Bottle server :59875
    
    User->>TrainMain: Start: deepspeed train.py --algo grpo
    activate TrainMain
    TrainMain->>TrainMain: importlib.import_module('algorithms.grpo')<br/>importlib.import_module('configs.config_grpo')
    TrainMain->>DeepSpeed: deepspeed.initialize(model, config)
    activate DeepSpeed
    
    TrainMain->>GenWorker: mp.Process(target=gen_worker).start()
    activate GenWorker
    GenWorker->>VLLM: LLM(model_path, gpu_memory_utilization=0.9)
    activate VLLM
    GenWorker->>Dataset: MsDataset.load('gsm8k', split='train')
    activate Dataset
    
    loop "Training Loop (all_steps iterations)"
        GenWorker->>Dataset: Sample Q_batch_size questions
        Dataset-->>GenWorker: question batch
        
        GenWorker->>VLLM: generate(prompts, SamplingParams(n=num_pre_Q))
        VLLM-->>GenWorker: outputs with token_ids, logprobs
        
        GenWorker->>GenWorker: Calculate rewards:<br/>reward_correct(answer, ground_truth)<br/>reward_format(answer_text)
        GenWorker->>GenWorker: Standardize advantages:<br/>normalized = (rewards - mean) / std
        
        GenWorker->>RefServer: POST /upload<br/>payload = {plen, merged_ids, rewards, gen_logps}
        RefServer->>RefServer: Queue batch for processing
        
        RefServer->>RefServer: batch_consumer thread:<br/>Compute ref_logprobs with reference model
        
        TrainMain->>RefServer: GET /get (poll for batch)
        RefServer-->>TrainMain: {inputs, rewards, refs, gen_logps}
        
        TrainMain->>DeepSpeed: Forward pass: logits = model(inputs)
        DeepSpeed->>DeepSpeed: per_token_logps = compute_logprobs(logits)
        DeepSpeed->>DeepSpeed: loss = algo.step(batch)<br/>Compute clipped objective + KL
        
        DeepSpeed->>DeepSpeed: Backward pass + optimizer step
        
        alt "Every gen_update_steps"
            TrainMain->>GenWorker: Q.put(engine.module.state_dict())
            GenWorker->>VLLM: model.load_state_dict(new_weights)
        end
        
        alt "Every save_steps"
            TrainMain->>TrainMain: Save checkpoint to disk
        end
    end
    
    deactivate Dataset
    deactivate VLLM
    deactivate GenWorker
    deactivate DeepSpeed
    deactivate TrainMain
    deactivate RefServer
```

**Diagram: End-to-End Data Flow with Code References**

This sequence diagram traces a complete training iteration from initialization through batch processing. Key points:

1. **Initialization**: The reference server must start first to accept connections. The training script then dynamically loads algorithm and config modules using `importlib`.

2. **Generation Loop**: The `gen_worker` subprocess continuously samples questions from GSM8K, generates multiple answers per question using vLLM, computes dual rewards (correctness + format), standardizes them as advantages, and uploads batches via HTTP.

3. **Training Loop**: The main process polls for batches, performs forward/backward passes through DeepSpeed, and periodically synchronizes weights to the generation worker.

4. **Reference Computation**: The reference server's `batch_consumer` thread computes reference log probabilities asynchronously, ensuring they're available when the training process fetches the batch.

**Sources**: [CODE/train.py:135-172](), [README.md:105-112]()

---

## GPU Allocation Strategy

The default GPU allocation separates compute-intensive operations across available hardware:

```mermaid
graph LR
    subgraph "GPU Allocation"
        GPU7["GPU 7<br/>ref_client.py<br/>(Reference Model)"]
        GPU2["GPU 2<br/>DeepSpeed rank 0"]
        GPU3["GPU 3<br/>DeepSpeed rank 1"]
        GPU4["GPU 4<br/>DeepSpeed rank 2"]
        GPU5["GPU 5<br/>DeepSpeed rank 3"]
        GPU6["GPU 6<br/>DeepSpeed rank 4"]
        GPU1["GPU 1<br/>gen_worker<br/>(vLLM Inference)"]
    end
    
    RefClient["ref_client.py"] --> GPU7
    TrainScript["train.py<br/>CUDA_VISIBLE_DEVICES=2,3,4,5,6"] --> GPU2
    TrainScript --> GPU3
    TrainScript --> GPU4
    TrainScript --> GPU5
    TrainScript --> GPU6
    GenWorker["gen_worker subprocess<br/>gen_device=1"] --> GPU1
```

**Diagram: GPU Resource Allocation**

This allocation strategy achieves:

- **Isolated inference**: vLLM on GPU 1 runs without contention from training gradients
- **Distributed training**: DeepSpeed ZeRO-2/3 shards model states across GPUs 2-6
- **Dedicated reference**: GPU 7 handles reference log probability computation without blocking training or generation

The allocation is configurable via:
- `CUDA_VISIBLE_DEVICES` environment variable for training GPUs
- `gen_device` parameter in config files (e.g., `config_grpo.py`)
- Hardcoded `gen_device = 1` in `train.py:14` (can be modified)

**Sources**: [CODE/train.py:14](), [README.md:105-112](), [CODE/configs/config_grpo.py:1-10]()

---

## Dynamic Algorithm Loading

The system's modularity is achieved through runtime algorithm selection:

```mermaid
graph TB
    CLI["deepspeed train.py --algo VARIANT"]
    ArgParse["argparse.ArgumentParser<br/>args.algo"]
    
    CLI --> ArgParse
    
    ArgParse --> ImportAlgo["importlib.import_module<br/>f'algorithms.{args.algo}'"]
    ArgParse --> ImportConfig["importlib.import_module<br/>f'configs.config_{args.algo}'"]
    
    subgraph "Algorithm Module: algorithms/{algo}.py"
        AlgoClass["class Algorithm:<br/>def __init__(engine, tokenizer, ...)<br/>def step(batch) -> loss<br/>"]
        GenWorkerFunc["def gen_worker(Q, model_path, ...):<br/>while True: generate & upload"]
    end
    
    subgraph "Config Module: configs/config_{algo}.py"
        ConfigClass["@dataclass<br/>class Config:<br/>model_path, beta, clip_param, ..."]
        MakeDSConfig["def make_ds_config(cfg) -> dict:<br/>return DeepSpeed JSON config"]
    end
    
    ImportAlgo --> AlgoClass
    ImportAlgo --> GenWorkerFunc
    ImportConfig --> ConfigClass
    ImportConfig --> MakeDSConfig
    
    ConfigClass --> Instantiate["cfg = Config()"]
    MakeDSConfig --> DSConfig["ds_config = make_ds_config(cfg)"]
    
    AlgoClass --> AlgoInstance["algo = Algorithm(engine, tokenizer, beta=cfg.beta, ...)"]
    
    GenWorkerFunc --> SpawnProc["mp.Process(target=gen_worker, args=(Q, cfg.model_path, ...))"]
    DSConfig --> DeepSpeedInit["deepspeed.initialize(config=ds_config, model=model)"]
    
    DeepSpeedInit --> Engine["DeepSpeed Engine"]
    Engine --> AlgoInstance
    
    AlgoInstance --> StepMethod["Training loop calls:<br/>loss = algo.step(batch)"]
    SpawnProc --> GenLoop["Generation subprocess executes:<br/>gen_worker() loop"]
```

**Diagram: Dynamic Algorithm Loading Flow**

The loading mechanism works as follows:

1. **Command-line parsing**: `argparse` extracts the `--algo` flag (e.g., `--algo grpo`)
2. **Module import**: `importlib.import_module(f"algorithms.{args.algo}")` loads the algorithm Python module at runtime
3. **Class extraction**: `algo_mod.Algorithm` retrieves the `Algorithm` class from the module
4. **Function extraction**: `getattr(AlgoClass, "gen_worker")` retrieves the generation function
5. **Instantiation**: The algorithm instance is created with config parameters unpacked as keyword arguments

This design enables adding new algorithms by simply creating two files (`algorithms/new_algo.py` and `configs/config_new_algo.py`) without modifying `train.py`.

**Sources**: [CODE/train.py:40-128](), [CODE/README.md:4-5]()

---

## Configuration Structure

Each algorithm variant defines its configuration as a Python `dataclass`:

| Config Field | Type | Purpose | Example Value |
|--------------|------|---------|---------------|
| `model_path` | `str` | Path to pretrained model weights | `"/data/models/Qwen2.5-1.5B-Instruct"` |
| `gen_device` | `int` | GPU device for vLLM generation | `1` |
| `ref_server` | `str` | Reference server URL | `"http://localhost:59875"` |
| `all_steps` | `int` | Total training iterations | `10000` |
| `Q_batch_size` | `int` | Questions per generation batch | `4` |
| `num_pre_Q` | `int` | Samples generated per question | `8` |
| `train_batch_size` | `int` | Training batch size (per GPU) | `2` |
| `gen_update_steps` | `int` | Frequency of weight synchronization | `5` |
| `save_steps` | `int` | Checkpoint save interval | `1000` |
| `beta` | `float` | KL divergence coefficient | `0.02` |
| `clip_param` | `float` | PPO clipping parameter (ε) | `0.2` |
| `compute_gen_logps` | `bool` | Whether to compute logprobs during generation | `True` |

Algorithm-specific parameters (e.g., `eps_up`, `eps_down` for DAPO) are added to the config and conditionally extracted during instantiation.

The `make_ds_config(cfg)` function translates these parameters into a DeepSpeed configuration dictionary with ZeRO optimization, mixed precision, and optimizer settings.

**Sources**: [CODE/configs/config_grpo.py:1-40](), [CODE/train.py:117-128]()

---

## Process Synchronization

The system uses several synchronization mechanisms to coordinate distributed processes:

### 1. DeepSpeed Distributed Barriers

```python
# CODE/train.py:155, 161, 164, 172
dist.barrier()
```

Called before and after critical operations (weight updates, checkpointing) to ensure all ranks complete before proceeding.

### 2. Rank-Conditional Execution

```python
# CODE/train.py:146
if dist.get_rank() == 0:
    # Only rank 0 performs I/O operations
```

Prevents race conditions by designating rank 0 for:
- Spawning the generation subprocess
- Sending weight updates via the multiprocessing queue
- Saving checkpoints to disk
- Logging to WandB

### 3. Polling Loop

```python
# CODE/train.py:136-140
batch = get_batch(cfg.ref_server)
while batch is None:
    print('waiting for batch...')
    time.sleep(1)
    batch = get_batch(cfg.ref_server)
```

The training process polls the reference server until a batch is available, providing backpressure if generation is slower than training.

**Sources**: [CODE/train.py:135-172]()

---

## Summary

The Awesome-GRPO core architecture achieves modularity and scalability through:

1. **Process separation**: Independent training, generation, and reference computation processes
2. **HTTP-based batch exchange**: Decoupled communication via the reference server's REST API
3. **Multiprocessing queue**: Efficient weight synchronization between training and generation
4. **Dynamic algorithm loading**: Runtime algorithm selection via `importlib`
5. **Distributed training**: DeepSpeed ZeRO optimization across multiple GPUs
6. **GPU specialization**: Dedicated GPUs for inference, training, and reference computation

This design allows researchers to focus on algorithm development (implementing `Algorithm.step()` and `gen_worker()`) without modifying infrastructure code.

**Sources**: [README.md:1-144](), [CODE/README.md:1-187](), [CODE/train.py:1-179]()

---

