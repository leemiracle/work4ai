<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-Coder · page 6 Evaluation Framework · fetched 2026-11-18 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/__init__.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/__init__.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/arguments.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/arguments.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py)
- [qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py](qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py)
- [qwencoder-eval/base/benchmarks/bird-spider/sql_suites/comparator.py](qwencoder-eval/base/benchmarks/bird-spider/sql_suites/comparator.py)
- [qwencoder-eval/instruct/README.md](qwencoder-eval/instruct/README.md)
- [qwencoder-eval/instruct/evaluate.sh](qwencoder-eval/instruct/evaluate.sh)

</details>



The Evaluation Framework provides a comprehensive, modular system for testing Qwen3-Coder models across diverse coding benchmarks. It implements a unified `Task` abstraction that standardizes dataset loading, prompt generation, model inference, and metric computation. The framework supports multiple inference backends (vLLM, OpenAI API, HuggingFace Transformers) and enables parallel execution across different benchmark types.

For details on specific benchmark categories, see:
- SQL Generation Benchmarks: [Bird and Spider](#6.2)
- Code Generation and Instruction Following: [CodeArena, IFEvalCode](#6.3)
- Fill-in-the-Middle Benchmarks: [HumanEval-infilling, CCEval](#6.4)
- Repository-level Benchmarks: [ExecRepoBench](#6.5)

For information on the Task abstraction and evaluation orchestration patterns, see [Evaluation System Architecture](#6.1).

---

## System Architecture

The evaluation framework is built around three core abstractions: the `Task` interface, the `TASK_REGISTRY` pattern for task discovery, and pluggable generation backends.

### Task Abstraction and Registry Pattern

```mermaid
graph TB
    subgraph "Task Interface"
        Task["Task (ABC)<br/>base.py"]
        Task -->|"abstract methods"| Methods["get_dataset()<br/>get_prompt(doc)<br/>get_reference(doc)<br/>postprocess_generation()<br/>process_results()"]
    end
    
    subgraph "Concrete Tasks"
        SpiderDev["SpiderDev<br/>spider_dev.py"]
        BirdDev["BirdDev<br/>bird_dev.py"]
        SqlTaskBase["SqlTaskBase<br/>sql_task_base.py"]
        OtherTasks["Other Task Classes"]
    end
    
    subgraph "Task Registry"
        Registry["TASK_REGISTRY<br/>tasks/__init__.py"]
        GetTask["get_task(task_name)"]
    end
    
    Task --> SqlTaskBase
    SqlTaskBase --> SpiderDev
    SqlTaskBase --> BirdDev
    Task --> OtherTasks
    
    SpiderDev --> Registry
    BirdDev --> Registry
    OtherTasks --> Registry
    
    Registry --> GetTask
    GetTask --> Evaluator["Evaluator<br/>evaluator.py"]
```

**Task Base Class**

The `Task` abstract base class defines the evaluation interface. Each benchmark implements this interface to integrate with the framework.

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py:7-83]()

Key abstract methods:
- `get_dataset()`: Returns the evaluation dataset as an iterable
- `get_prompt(doc)`: Constructs the prompt for a single example
- `get_reference(doc)`: Extracts the ground truth reference
- `postprocess_generation(generation, idx)`: Cleans up model output
- `process_results(generations, references)`: Computes evaluation metrics

Each `Task` subclass sets `DATASET_PATH` and `DATASET_NAME` class attributes to specify the dataset location (HuggingFace Hub path or local JSON file).

**Task Registry**

The `TASK_REGISTRY` dictionary maps string identifiers to Task classes, enabling dynamic task loading:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py:9-28]()

```python
TASK_REGISTRY = {
    "spider-dev": spider_dev.SpiderDev,
    "bird-dev": bird_dev.BirdDev
}
```

The `get_task(task_name, args)` function retrieves and instantiates tasks, automatically passing relevant arguments based on the task's constructor signature using introspection.

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py:7-83](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py:1-29]()

---

### Generation Backend Architecture

The framework supports three inference backends with a unified interface. Each backend implements a generation function that accepts a `Task`, dataset, model, tokenizer, and arguments:

```mermaid
graph LR
    subgraph "Generation Backends"
        HF["parallel_generations()<br/>HuggingFace + Accelerate"]
        VLLM["vllm_generation()<br/>vLLM Engine"]
        OpenAI["openai_generation()<br/>OpenAI API"]
    end
    
    subgraph "Backend Selection"
        Evaluator["Evaluator.__init__()"]
        BackendArg["args.backend"]
    end
    
    subgraph "Common Interface"
        Input["task, dataset,<br/>model, tokenizer,<br/>n_tasks, args"]
        Output["generations<br/>List[List[str]]"]
    end
    
    BackendArg -->|"vllm"| VLLM
    BackendArg -->|"openai"| OpenAI
    BackendArg -->|"default"| HF
    
    Evaluator --> BackendArg
    
    Input --> HF
    Input --> VLLM
    Input --> OpenAI
    
    HF --> Output
    VLLM --> Output
    OpenAI --> Output
```

**HuggingFace Backend** (`parallel_generations`)

Uses HuggingFace Transformers with Accelerate for distributed generation:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:46-158]()

Features:
- Distributed generation across multiple GPUs via Accelerate
- Custom stopping criteria (`EndOfFunctionCriteria`, `TooLongFunctionCriteria`)
- Support for 4-bit/8-bit quantized models
- Chat mode via `ChatTokenizedDataset` or completion mode via `TokenizedDataset`
- Beam search and sampling strategies

**vLLM Backend** (`vllm_generation`)

Uses vLLM for high-throughput inference:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:178-209]()

Features:
- Ray-based distributed execution
- `SamplingParams` for generation control
- Automatic batching and paging for efficient memory usage
- Stops on predefined EOS tokens: `[";", "<pad>", "<|endoftext|>", "</s>", "<|im_end|>"]`

**OpenAI API Backend** (`openai_generation`)

Asynchronous generation using OpenAI-compatible API endpoints:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:212-252]()

Features:
- Async/await pattern with `AsyncOpenAI` client
- Automatic retry logic on failures
- Progress tracking via `tqdm_asyncio`
- Configurable base URL and API key from environment variables

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:46-252](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:32-101]()

---

## Evaluation Lifecycle

The evaluation process follows a standardized pipeline from dataset loading through metric computation:

```mermaid
graph TD
    Start["Evaluator.evaluate(task_name)"]
    
    Start --> GetTask["get_task(task_name, args)"]
    GetTask --> LoadDataset["task.get_dataset()"]
    
    LoadDataset --> GenText["generate_text()"]
    
    subgraph "Generation Phase"
        GenText --> BuildPrompts["Build prompts:<br/>task.get_prompt(doc)"]
        BuildPrompts --> SelectBackend{Backend?}
        
        SelectBackend -->|vllm| VLLMGen["vllm_generation()"]
        SelectBackend -->|openai| OpenAIGen["openai_generation()"]
        SelectBackend -->|default| HFGen["parallel_generations()"]
        
        VLLMGen --> RawGen["Raw generations"]
        OpenAIGen --> RawGen
        HFGen --> RawGen
        
        RawGen --> Postprocess["task.postprocess_generation()"]
    end
    
    Postprocess --> GetRefs["Extract references:<br/>task.get_reference(doc)"]
    
    GetRefs --> SaveGen{Save generations?}
    SaveGen -->|yes| SaveFile["Write to JSON"]
    SaveGen -->|no| Compute
    SaveFile --> Compute
    
    Compute["task.process_results(<br/>generations, references)"]
    Compute --> Results["Return metrics dict"]
```

**Phase 1: Task Initialization**

The `Evaluator` retrieves the task from the registry and loads the dataset:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:59-64]()

The task's `get_dataset()` method returns an iterable (typically a HuggingFace Dataset split) and references are extracted for each example.

**Phase 2: Prompt Construction**

For each dataset example, `task.get_prompt(doc)` constructs the input prompt. The prompt format varies by task:
- **SQL tasks**: Schema + question + "SELECT " prefix
- **Chat tasks**: Messages formatted with chat template
- **FIM tasks**: Prefix and suffix with special tokens

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:26-27]()

**Phase 3: Generation**

The evaluator selects the appropriate backend and generates completions. The `Evaluator.__init__()` method initializes the model based on `args.backend`:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:36-51]()

Generation produces a list of lists: `generations[i][j]` is the j-th completion for the i-th task.

**Phase 4: Post-processing**

Task-specific post-processing cleans up model outputs. For SQL tasks, this includes:
- Removing newlines and semicolons
- Stopping at stop tokens
- Appending database ID as metadata

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:42-56]()

**Phase 5: Metric Computation**

The task's `process_results()` method compares generations against references and returns evaluation metrics. This is task-dependent (e.g., execution accuracy, denotational equivalence, exact match).

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:59-128](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:23-59]()

---

## Dataset and Prompt Management

The framework provides utilities for efficient dataset handling and prompt formatting across different interaction modes.

### Tokenized Datasets

```mermaid
graph TB
    subgraph "Dataset Classes"
        TokenizedDataset["TokenizedDataset<br/>utils.py"]
        ChatTokenizedDataset["ChatTokenizedDataset<br/>utils.py"]
    end
    
    subgraph "Prompt Modes"
        Normal["Normal Completion<br/>str prompt"]
        Infill["Fill-in-Middle<br/>dict: prefix, suffix"]
        Instruction["Instruction Tuning<br/>dict: instruction, context"]
        Chat["Chat Messages<br/>list of dicts"]
    end
    
    subgraph "Processing"
        Tokenize["Tokenizer.encode()"]
        ChatTemplate["tokenizer.apply_chat_template()"]
        DataLoader["PyTorch DataLoader"]
    end
    
    Normal --> TokenizedDataset
    Infill --> TokenizedDataset
    Instruction --> TokenizedDataset
    Chat --> ChatTokenizedDataset
    
    TokenizedDataset --> Tokenize
    ChatTokenizedDataset --> ChatTemplate
    
    Tokenize --> DataLoader
    ChatTemplate --> DataLoader
    
    DataLoader --> Generation["complete_code()"]
```

**TokenizedDataset**

Handles standard completion, fill-in-middle, and instruction-tuning modes:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py:13-158]()

Key features:
- Detects prompt format from `task.get_prompt()` return type:
  - `str`: Normal completion mode
  - `dict` with keys `{"prefix", "suffix"}`: Infill mode
  - `dict` with keys `{"instruction", "context"}`: Instruction mode
- Creates multiple copies of each prompt (controlled by `n_copies`)
- Handles encoder-decoder models via separate encoder prompts
- Supports custom instruction tokens for delimiters

**ChatTokenizedDataset**

Specialized for chat-formatted prompts:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py:160-253]()

Uses `tokenizer.apply_chat_template()` to format messages with the model's chat template. Tracks input string lengths for accurate post-processing.

**Generation with Stopping Criteria**

The `complete_code()` function orchestrates generation with custom stopping logic:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py:301-420]()

Custom stopping criteria:
- `EndOfFunctionCriteria`: Stops when any task-specific stop string appears
- `TooLongFunctionCriteria`: Prevents runaway generation by limiting length to a multiplier of input length

The function also handles:
- Parsing infill completions to extract middle content
- Parsing instruction-tuned outputs to extract code blocks
- Removing special tokens and prefixes

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/utils.py:13-420](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/generation.py:17-82]()

---

## SQL Benchmark Implementation

The SQL benchmarks (Bird and Spider) demonstrate the Task abstraction with specialized result comparison logic.

### SQL Task Structure

```mermaid
graph TD
    subgraph "Task Hierarchy"
        SqlTaskBase["SqlTaskBase<br/>sql_task_base.py"]
        SpiderDev["SpiderDev<br/>DATASET_PATH: spider-dev.json"]
        BirdDev["BirdDev<br/>DATASET_PATH: bird-dev.json"]
        BirdDevNoKG["BirdDevNoKG<br/>DATASET_PATH: bird-dev-nokg.json"]
    end
    
    subgraph "Data Format"
        DatasetItem["doc = {<br/>  'instruction': str,<br/>  'output': str,<br/>  'db_id': str<br/>}"]
    end
    
    subgraph "Prompt Construction"
        Prompt["instruction + '\\nSELECT '"]
    end
    
    subgraph "Post-processing"
        CleanSQL["Remove newlines,<br/>semicolons, </s>"]
        AppendDB["Append '\\t----- SQL-EVAL -----\\t{db_id}'"]
    end
    
    subgraph "Evaluation"
        Comparator["comparator.py<br/>result_eq()"]
        Denotational["Denotational<br/>Equivalence Check"]
    end
    
    SqlTaskBase --> SpiderDev
    SqlTaskBase --> BirdDev
    SqlTaskBase --> BirdDevNoKG
    
    DatasetItem --> Prompt
    Prompt --> Generation["Model Generation"]
    Generation --> CleanSQL
    CleanSQL --> AppendDB
    AppendDB --> Comparator
    Comparator --> Denotational
```

**SqlTaskBase Implementation**

The base class for SQL tasks defines standard stop words and output formatting:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:7-60]()

Stop words include `[";", "</s>", "<pad>", "<|endoftext|>", "Question:", "Answer:"]` to prevent the model from continuing beyond the query.

The `get_prompt()` method appends `"SELECT "` to the instruction, providing a prefix to encourage SQL generation.

Post-processing:
1. Replace newlines with spaces
2. Remove semicolons and `</s>` tokens
3. Stop at any stop token
4. Append a special separator and database ID for execution/comparison

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:42-56]()

**Concrete Task Classes**

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py:1-7]()
[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py:1-12]()

These minimal subclasses only need to specify the dataset path. All other behavior is inherited from `SqlTaskBase`.

**Denotational Equivalence Checking**

The SQL comparator implements sophisticated result equivalence checking that accounts for column and row permutations:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/sql_suites/comparator.py:61-106]()

Algorithm:
1. **Quick rejection**: Check if unordered rows match as sets (fast path)
2. **Column permutation search**: Enumerate possible column permutations
3. **Constraint optimization**: Sample rows to prune impossible permutations
4. **Row permutation check**: For each valid column permutation, check if row multisets match

Helper functions:
- `unorder_row()`: Sorts values within a row for comparison
- `quick_rej()`: Fast set-based rejection
- `multiset_eq()`: Checks if two lists have the same element counts
- `permute_tuple()`: Reorders tuple elements according to a permutation

The `result_eq()` function returns `True` if the two SQL results are denotationally equivalent (same data, possibly different column/row order).

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/sql_task_base.py:1-60](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/spider_dev.py:1-7](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/bird_dev.py:1-12](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/sql_suites/comparator.py:1-114]()

---

## Benchmark Organization

The evaluation framework organizes benchmarks into two main categories with separate directory structures:

### Directory Structure

| Directory | Purpose | Benchmark Types |
|-----------|---------|-----------------|
| `qwencoder-eval/base/` | Base model evaluation (pre-instruction-tuning) | SQL (Bird, Spider), Code Completion (CCEval), FIM benchmarks, Repository-level (ExecRepoBench) |
| `qwencoder-eval/instruct/` | Instruction-tuned model evaluation | CodeArena, IFEvalCode, EvalPlus, BigCodeBench, MultiPL-E, Aider, LiveCodeBench, CRUXEval |

### Instruct Evaluation Suite

The instruct directory contains a unified evaluation script that runs multiple benchmarks:

[qwencoder-eval/instruct/evaluate.sh:1-35]()

The script orchestrates evaluation across multiple conda environments (one per benchmark for dependency isolation):

```bash
cd ${ROOT_DIR}/eval-dev-quality
bash test.sh ${MODEL_DIR} ${TP} ${OUTPUT_DIR}/eval-dev-quality

cd ${ROOT_DIR}/aider;
bash test.sh ${MODEL_DIR} ${TP} ${OUTPUT_DIR}/aider

cd ${ROOT_DIR}/multipl_e/chat;
bash test.sh ${MODEL_DIR} ${TP} ${OUTPUT_DIR}/MultiPL-E
# ... additional benchmarks
```

Each benchmark subdirectory contains:
- `requirements.txt`: Benchmark-specific dependencies
- `test.sh`: Execution script
- Evaluation code specific to that benchmark

### Quantization Evaluation

The instruct benchmarks include comprehensive quantization testing across multiple formats:

[qwencoder-eval/instruct/README.md:35-92]()

Evaluated quantization methods:
- AWQ (Activation-aware Weight Quantization)
- GPTQ (Int8, Int4)
- GGUF (Q8_0, Q6_K, Q5_K_M, Q5_0, Q4_K_M, Q4_0, Q3_K_M, Q2_K)

The README documents performance metrics across:
- **Python benchmarks**: HumanEval (HE), HumanEval+ (HE+), MBPP, MBPP+, BigCodeBench, LiveCodeBench
- **Multi-language benchmarks**: Python, Java, C++, C#, TypeScript, JavaScript, PHP, Bash
- **Specialized tasks**: Aider (code editing), CRUXEval (code reasoning), Spider/Bird (SQL)

**Sources:** [qwencoder-eval/instruct/evaluate.sh:1-35](), [qwencoder-eval/instruct/README.md:1-93]()

---

## Configuration and Arguments

The evaluation framework uses dataclass-based configuration for consistent parameter management.

### EvalArguments

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/arguments.py:5-35]()

Core configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prefix` | str | `""` | Prefix to add to prompts (e.g., `"<\| file ext=.py \|>\n"` for InCoder) |
| `do_sample` | bool | `False` | Enable sampling from output distribution |
| `temperature` | float | `0.2` | Sampling temperature |
| `top_k` | int | `0` | Top-k filtering parameter |
| `top_p` | float | `0.95` | Nucleus sampling parameter |
| `n_samples` | int | `1` | Number of completions per task |
| `num_beams` | int | `1` | Beam search width |
| `seed` | int | `0` | Random seed |

Additional arguments are typically passed via command-line and include:
- `model`: Model name or path
- `backend`: Generation backend (`"vllm"`, `"openai"`, or default HuggingFace)
- `max_new_tokens`: Maximum tokens to generate
- `batch_size`: Batch size for generation
- `limit`: Number of tasks to evaluate (default: all)
- `limit_start`: Starting index in dataset
- `save_generations_path`: Path to save generated outputs
- `allow_code_execution`: Permission flag for code execution metrics

### Evaluator Configuration

The `Evaluator` class initializes models based on backend selection:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:34-51]()

**vLLM backend:**
```python
self.model = LLM(
    model=args.model,
    max_model_len=8192,
    trust_remote_code=True,
    distributed_executor_backend='ray',
    tensor_parallel_size=int(os.getenv("VLLM_N_GPUS", 1)),
)
```

**OpenAI backend:**
```python
self.model = AsyncOpenAI(
    base_url=os.getenv("OPENAI_API_BASE"),
    api_key=os.getenv("OPENAI_API_KEY"),
)
```

Environment variables control distributed execution (`VLLM_N_GPUS`), API endpoints (`OPENAI_API_BASE`), and code execution permissions (`HF_ALLOW_CODE_EVAL`).

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/arguments.py:1-35](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/evaluator.py:32-128]()

---

## Extension Pattern

Adding a new benchmark requires implementing the `Task` interface and registering it in the task registry.

### Implementing a Custom Task

```mermaid
graph TB
    subgraph "1. Extend Task"
        CreateClass["class MyTask(Task)"]
        SetPaths["DATASET_PATH = '...'<br/>DATASET_NAME = '...'"]
    end
    
    subgraph "2. Implement Required Methods"
        GetDataset["get_dataset()<br/>return self.dataset['split']"]
        GetPrompt["get_prompt(doc)<br/>return formatted_prompt"]
        GetRef["get_reference(doc)<br/>return ground_truth"]
        Postprocess["postprocess_generation()<br/>return cleaned_output"]
        ProcessResults["process_results()<br/>return {'metric': value}"]
    end
    
    subgraph "3. Register Task"
        UpdateRegistry["TASK_REGISTRY['my-task']<br/>= MyTask"]
    end
    
    subgraph "4. Use Task"
        GetTask["task = get_task('my-task')"]
        RunEval["evaluator.evaluate('my-task')"]
    end
    
    CreateClass --> SetPaths
    SetPaths --> GetDataset
    GetDataset --> GetPrompt
    GetPrompt --> GetRef
    GetRef --> Postprocess
    Postprocess --> ProcessResults
    ProcessResults --> UpdateRegistry
    UpdateRegistry --> GetTask
    GetTask --> RunEval
```

**Step 1: Create Task Class**

Inherit from `Task` and specify dataset location:

```python
from code_eval.base import Task

class MyTask(Task):
    DATASET_PATH = "path/to/dataset"  # HF Hub path or local JSON
    DATASET_NAME = None  # Optional subset name
    
    def __init__(self):
        super().__init__(
            stop_words=["my", "stop", "tokens"],
            requires_execution=False
        )
```

**Step 2: Implement Abstract Methods**

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py:38-83]()

```python
def get_dataset(self):
    """Return the split to evaluate on"""
    return self.dataset["test"]

def get_prompt(self, doc):
    """Format the input prompt"""
    return f"Question: {doc['question']}\nAnswer:"

def get_reference(self, doc):
    """Extract ground truth"""
    return doc["answer"]

def postprocess_generation(self, generation, idx):
    """Clean up model output"""
    return generation.strip()

def process_results(self, generations, references):
    """Compute metrics"""
    correct = sum(
        gen[0] == ref 
        for gen, ref in zip(generations, references)
    )
    return {"exact_match": correct / len(references)}
```

**Step 3: Register Task**

Add the task to the registry in `tasks/__init__.py`:

[qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py:9-12]()

```python
TASK_REGISTRY = {
    # ... existing tasks
    "my-task": MyTask,
}
```

**Step 4: Run Evaluation**

```python
evaluator = Evaluator(args)
results = evaluator.evaluate("my-task")
```

The framework handles all dataset loading, prompt batching, generation, post-processing, and metric computation automatically.

**Sources:** [qwencoder-eval/base/benchmarks/bird-spider/code_eval/base.py:7-83](), [qwencoder-eval/base/benchmarks/bird-spider/code_eval/tasks/__init__.py:1-29]()

---

