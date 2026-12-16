<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Quest · page 5 Evaluation · fetched 2026-11-22 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [evaluation/LongBench/pred.py](evaluation/LongBench/pred.py)

</details>



This page documents the Quest evaluation framework, which provides comprehensive testing of both accuracy and efficiency metrics. The framework supports three main accuracy benchmarks (LongBench, Passkey Retrieval, and PG-19 Perplexity) and multiple efficiency measurement tools (kernel benchmarks, end-to-end profiling). For detailed information about specific evaluation types, see [LongBench Evaluation](#5.1), [Passkey Retrieval](#5.2), [Perplexity Evaluation](#5.3), and [Performance Results](#5.4). For efficiency benchmarking tools, see [Kernel Benchmarks](#6.1) and [End-to-End Benchmarks](#6.2).

## Evaluation Framework Architecture

The Quest evaluation framework is organized into two primary dimensions: accuracy testing and efficiency measurement. The accuracy dimension evaluates Quest's ability to maintain quality while reducing KV cache size, while the efficiency dimension measures throughput, latency, and memory bandwidth improvements.

**Evaluation Framework Structure**

```mermaid
graph TB
    subgraph "Accuracy Evaluation"
        LongBench["LongBench Tasks<br/>evaluation/LongBench/"]
        Passkey["Passkey Retrieval<br/>evaluation/passkey_retrieval.py"]
        Perplexity["PG-19 Perplexity<br/>evaluation/ppl_eval.py"]
    end
    
    subgraph "Efficiency Evaluation"
        KernelTests["Kernel Unit Tests<br/>kernels/src/test/"]
        KernelBench["Kernel Benchmarks<br/>kernels/src/bench/"]
        E2EBench["End-to-End Benchmarks<br/>scripts/bench_textgen.py"]
        Profiling["PyTorch Profiler<br/>scripts/profile_textgen.py"]
    end
    
    subgraph "Configuration Management"
        M2P["model2path.json<br/>model paths"]
        M2L["model2maxlen.json<br/>context limits"]
        D2P["dataset2prompt.json<br/>prompt templates"]
        D2L["dataset2maxlen.json<br/>generation limits"]
    end
    
    subgraph "Evaluation Scripts"
        LongBenchScript["scripts/longbench.sh"]
        PasskeyScript["scripts/passkey.sh"]
        PPLScript["scripts/ppl_eval.sh"]
        EfficiencyScript["scripts/bench_efficiency_e2e.sh"]
        KernelScript["scripts/bench_kernels.sh"]
    end
    
    subgraph "Model Integration"
        QuestAttnEval["enable_quest_attention_eval()<br/>evaluation/quest_attention.py"]
        LlamaKV["enable_tuple_kv_cache_for_llama()<br/>evaluation/llama.py"]
        MistralKV["enable_tuple_kv_cache_for_mistral()<br/>evaluation/mistral.py"]
    end
    
    LongBenchScript --> LongBench
    PasskeyScript --> Passkey
    PPLScript --> Perplexity
    EfficiencyScript --> E2EBench
    KernelScript --> KernelBench
    
    M2P --> LongBench
    M2L --> LongBench
    D2P --> LongBench
    D2L --> LongBench
    
    QuestAttnEval --> LongBench
    QuestAttnEval --> Passkey
    QuestAttnEval --> Perplexity
    
    LlamaKV --> QuestAttnEval
    MistralKV --> QuestAttnEval
    
    KernelTests -.->|"validates correctness"| KernelBench
```

Sources: [README.md:57-127](), [evaluation/LongBench/pred.py:1-326]()

## Accuracy Evaluation Components

Quest's accuracy evaluation measures how well the query-aware sparsity mechanism maintains model quality across different token budgets. The framework tests three distinct aspects of long-context understanding.

### Evaluation Tasks

| Benchmark | Purpose | Task Count | Metrics | Configuration Files |
|-----------|---------|------------|---------|-------------------|
| **LongBench** | Long-context understanding across 6 NLP tasks | 6 tasks (qasper, narrativeqa, hotpotqa, multifieldqa_en, gov_report, triviaqa) | F1, Accuracy, Rouge | dataset2prompt.json, dataset2maxlen.json |
| **LongBench-E** | Extended context evaluation | 13 tasks | F1, Accuracy, Rouge | Same as LongBench |
| **Passkey Retrieval** | Information retrieval from long contexts | 1 task with depth sweeps | Exact Match | model2maxlen.json |
| **PG-19 Perplexity** | Language modeling quality | Continuous text evaluation | Perplexity | model2path.json |

Sources: [README.md:57-73](), [evaluation/LongBench/pred.py:266-280]()

### Token Budget Configurations

Quest is evaluated across multiple token budget settings to demonstrate the accuracy-efficiency trade-off:

- **Full Cache**: Standard transformers with complete KV cache (baseline)
- **token_budget=256**: Aggressive sparsity (256 tokens retained)
- **token_budget=512**: High sparsity (512 tokens retained)
- **token_budget=1024**: Moderate sparsity (1024 tokens retained)
- **token_budget=2048**: Low sparsity (2048 tokens retained)
- **token_budget=32768**: Minimal sparsity (approximates FlashInfer behavior)

The token budget is configured via the `--token_budget` command-line argument in evaluation scripts.

Sources: [evaluation/LongBench/pred.py:44](), [README.md:126]()

## Efficiency Evaluation Components

Efficiency evaluation measures Quest's performance improvements at two levels: individual CUDA kernels and complete end-to-end text generation.

### Kernel-Level Evaluation

**Kernel Testing and Benchmarking Pipeline**

```mermaid
graph LR
    subgraph "CUDA Kernels"
        AppendDecode["AppendPagedKVCacheDecode"]
        AppendPrefill["AppendPagedKVCachePrefill"]
        QKRotary["QKApplyRotaryInPlace"]
    end
    
    subgraph "Correctness Testing"
        GTest["GoogleTest Framework<br/>kernels/src/test/"]
        TestBatchDecode["test_batch_decode"]
        TestBatchPrefill["test_batch_prefill"]
        TestQKRotary["test_qk_apply_rotary_in_place"]
    end
    
    subgraph "Performance Benchmarking"
        NVBench["NVBench Framework"]
        BenchDecode["bench_batch_decode"]
        BenchPrefill["bench_batch_prefill"]
        BenchRotary["bench_qk_apply_rotary_in_place"]
    end
    
    subgraph "Python Operator Testing"
        PyTest["PyTest Framework<br/>quest/tests/"]
        TestOperators["test_*.py"]
    end
    
    AppendDecode --> TestBatchDecode
    AppendPrefill --> TestBatchPrefill
    QKRotary --> TestQKRotary
    
    TestBatchDecode --> BenchDecode
    TestBatchPrefill --> BenchPrefill
    TestQKRotary --> BenchRotary
    
    AppendDecode --> TestOperators
    AppendPrefill --> TestOperators
    
    BenchDecode --> NVBench
    BenchPrefill --> NVBench
    BenchRotary --> NVBench
```

Sources: [README.md:78-98]()

Kernel benchmarks are executed with configurable parameters:

```bash
cd kernels/build
./bench_batch_decode -a seqlen=4096 -a page_budget=[64,512]
```

This measures throughput (GB/s) and latency for different sequence lengths and page budgets. NVBench automatically sweeps parameter ranges and reports performance metrics.

Sources: [README.md:91-98]()

### End-to-End Evaluation

End-to-end efficiency is measured using `scripts/bench_textgen.py` and `scripts/profile_textgen.py`, which evaluate complete text generation pipelines including prefill, decode, and sampling phases.

Sources: [README.md:100-116]()

## Configuration Management

Quest uses four JSON configuration files to manage model paths, context lengths, and dataset-specific settings. These files centralize configuration across all evaluation scripts.

### Configuration Files

| File | Purpose | Example Entries | Used By |
|------|---------|----------------|---------|
| `config/model2path.json` | Maps model names to HuggingFace paths | `"longchat-v1.5-7b-32k": "lmsys/longchat-7b-v1.5-32k"` | All evaluation scripts |
| `config/model2maxlen.json` | Defines maximum context length per model | `"longchat-v1.5-7b-32k": 31500` | LongBench, Passkey |
| `config/dataset2prompt.json` | Task-specific prompt templates | `"qasper": "You are given a..."` | LongBench evaluation |
| `config/dataset2maxlen.json` | Maximum generation length per dataset | `"qasper": 128` | LongBench evaluation |

Sources: [evaluation/LongBench/pred.py:256-285]()

**Configuration Loading and Usage**

```mermaid
sequenceDiagram
    participant Script as "Evaluation Script<br/>pred.py"
    participant Config as "Configuration Files<br/>config/*.json"
    participant Model as "Model Loading<br/>load_model_and_tokenizer()"
    participant Quest as "Quest Initialization<br/>enable_quest_attention_eval()"
    participant Eval as "Evaluation Loop<br/>get_pred()"
    
    Script->>Config: Load model2path.json
    Script->>Config: Load model2maxlen.json
    Script->>Config: Load dataset2prompt.json
    Script->>Config: Load dataset2maxlen.json
    
    Script->>Model: model_path = model2path[model_name]
    Model->>Model: Load AutoModelForCausalLM
    Model->>Quest: Enable Quest if --quest flag set
    Quest->>Quest: Apply enable_quest_attention_eval()
    
    Script->>Eval: max_length = model2maxlen[model_name]
    Script->>Eval: prompt_format = dataset2prompt[dataset]
    Script->>Eval: max_gen = dataset2maxlen[dataset]
    
    Eval->>Eval: Process each example with config
```

Sources: [evaluation/LongBench/pred.py:256-285]()

## Running Evaluations

Quest provides shell scripts that orchestrate evaluation runs across multiple configurations. Each script handles model loading, Quest initialization, and result collection.

### Evaluation Scripts

**scripts/longbench.sh** - Runs LongBench evaluation:
```bash
bash scripts/longbench.sh
```

Executes `evaluation/LongBench/pred.py` with various token budgets across all LongBench tasks. Results are saved to `pred/{model_name}/{dataset}-{token_budget}.jsonl`.

**scripts/passkey.sh** - Runs Passkey Retrieval:
```bash
bash scripts/passkey.sh
```

Executes `evaluation/passkey_retrieval.py` to test information retrieval at various document positions and context lengths.

**scripts/ppl_eval.sh** - Runs PG-19 Perplexity:
```bash
bash scripts/ppl_eval.sh
```

Executes `evaluation/ppl_eval.py` to measure perplexity on the PG-19 dataset with sliding window evaluation.

Sources: [README.md:60-73]()

### Command-Line Arguments

The `evaluation/LongBench/pred.py` script accepts the following key arguments:

| Argument | Type | Description | Default |
|----------|------|-------------|---------|
| `--model` | str | Model name from model2path.json | Required |
| `--task` | str | LongBench task name | Required |
| `--quest` | flag | Enable Quest attention | False |
| `--token_budget` | int | Token budget for Quest | None |
| `--chunk_size` | int | Chunk size for processing | None |
| `--e` | flag | Evaluate on LongBench-E | False |

Example invocation:
```bash
python evaluation/LongBench/pred.py \
    --model longchat-v1.5-7b-32k \
    --task qasper \
    --quest \
    --token_budget 2048
```

Sources: [evaluation/LongBench/pred.py:21-48]()

## Model Integration for Evaluation

Quest modifies HuggingFace Transformers models to support query-aware sparsity during evaluation. This integration is managed through three key functions that enable Quest attention and configure KV cache formats.

**Model Integration Flow**

```mermaid
graph TB
    subgraph "Model Loading"
        LoadModel["load_model_and_tokenizer()<br/>pred.py:235-250"]
        AutoModel["AutoModelForCausalLM.from_pretrained()"]
        CheckModel["Check model type:<br/>llama/mistral"]
    end
    
    subgraph "KV Cache Format Modification"
        EnableLlama["enable_tuple_kv_cache_for_llama()<br/>evaluation/llama.py"]
        EnableMistral["enable_tuple_kv_cache_for_mistral()<br/>evaluation/mistral.py"]
    end
    
    subgraph "Quest Attention Integration"
        EnableQuest["enable_quest_attention_eval()<br/>evaluation/quest_attention.py"]
        ReplaceAttn["Replace attention modules"]
        ConfigQuest["Configure token_budget,<br/>chunk_size"]
    end
    
    subgraph "Model Ready for Evaluation"
        EvalModel["Model with Quest Attention"]
        RunEval["get_pred() evaluation loop"]
    end
    
    LoadModel --> CheckModel
    CheckModel -->|"llama/longchat"| EnableLlama
    CheckModel -->|"mistral"| EnableMistral
    EnableLlama --> AutoModel
    EnableMistral --> AutoModel
    AutoModel --> EnableQuest
    EnableQuest --> ReplaceAttn
    ReplaceAttn --> ConfigQuest
    ConfigQuest --> EvalModel
    EvalModel --> RunEval
```

Sources: [evaluation/LongBench/pred.py:235-250]()

### KV Cache Format Modification

Quest requires models to use tuple-based KV cache format instead of the default cache structures. This modification is applied before model loading:

[evaluation/LongBench/pred.py:236-239]() demonstrates the conditional application:

```python
if 'llama' in model_name.lower() or 'longchat' in model_name.lower():
    enable_tuple_kv_cache_for_llama()
if 'mistral' in model_name.lower():
    enable_tuple_kv_cache_for_mistral()
```

These functions modify the model's forward pass to return KV cache as tuples `(key_states, value_states)` rather than specialized cache objects.

Sources: [evaluation/LongBench/pred.py:236-239]()

### Quest Attention Activation

After model loading, Quest attention is conditionally enabled based on the `--quest` command-line flag:

[evaluation/LongBench/pred.py:247-248]() shows the activation:

```python
if args.quest:
    enable_quest_attention_eval(model, args)
```

The `enable_quest_attention_eval()` function (defined in `evaluation/quest_attention.py`) replaces standard attention modules with Quest's query-aware attention implementation, configuring token budget and chunk size from the args object.

Sources: [evaluation/LongBench/pred.py:247-248]()

### Evaluation Loop

The `get_pred()` function [evaluation/LongBench/pred.py:85-222]() executes the main evaluation loop:

1. **Prompt Construction**: Formats input using dataset-specific templates from `dataset2prompt.json`
2. **Context Truncation**: If input exceeds `max_length`, truncates to middle half + last half
3. **Prompt/Question Separation**: Splits prompt and question for prefill/decode simulation
4. **Prefill Phase**: Processes context with `model(input_ids, past_key_values=None, use_cache=True)`
5. **Question Processing**: Simulates decoding through question tokens
6. **Generation Phase**: Auto-regressively generates output tokens
7. **Post-Processing**: Applies model-specific output cleaning

This manual prefill/decode loop (rather than using `model.generate()`) enables detailed control over KV cache behavior and Quest's page selection mechanism.

Sources: [evaluation/LongBench/pred.py:85-222]()

## Output Structure

Evaluation results are organized into structured output directories:

```
pred/                          # LongBench predictions
├── {model_name}/
│   ├── {dataset}-full.jsonl   # Baseline (full cache)
│   ├── {dataset}-256.jsonl    # Quest with token_budget=256
│   ├── {dataset}-512.jsonl    # Quest with token_budget=512
│   ├── {dataset}-1024.jsonl   # Quest with token_budget=1024
│   └── {dataset}-2048.jsonl   # Quest with token_budget=2048

pred_e/                        # LongBench-E predictions
└── {model_name}/
    └── {dataset}_e-{budget}.jsonl

passkey_results/               # Passkey retrieval results
└── {model_name}/
    └── depth_{depth_ratio}_len_{context_length}.json

ppl_results/                   # Perplexity results
└── {model_name}/
    └── pg19_ppl_{token_budget}.json
```

Each prediction file contains JSONL entries with fields:
- `pred`: Generated prediction text
- `answers`: Ground truth answers
- `all_classes`: Valid answer classes (for classification tasks)
- `length`: Input sequence length

Sources: [evaluation/LongBench/pred.py:287-325]()

## Supported Models

The evaluation framework supports the following model families:

| Model | Model Name Key | Context Length | Supported Tasks |
|-------|---------------|----------------|-----------------|
| Llama-2-7B-Chat | `llama2-7b-chat-4k` | 4096 | LongBench |
| LongChat-v1.5-7B | `longchat-v1.5-7b-32k` | 32768 | All tasks |
| Vicuna-v1.5-7B | `vicuna-v1.5-7b-16k` | 16384 | All tasks |
| Llama-3.1-8B-Instruct | `Meta-Llama-3.1-8B-Instruct` | 128000 | All tasks |
| Mistral-7B-Instruct-v0.3 | `Mistral-7B-Instruct-v0.3` | 32768 | All tasks |
| XGen-7B | `xgen-7b-8k` | 8192 | LongBench |
| InternLM-7B | `internlm-7b-8k` | 8192 | LongBench |
| ChatGLM2-6B | `chatglm2-6b` | 8192 | LongBench |
| ChatGLM2-6B-32K | `chatglm2-6b-32k` | 32768 | LongBench |
| ChatGLM3-6B-32K | `chatglm3-6b-32k` | 32768 | LongBench |

Models are specified via the `--model` argument and resolved through `config/model2path.json`.

Sources: [evaluation/LongBench/pred.py:27-39](), [README.md:58]()

---

