<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · page 5 Evaluation & Benchmarks · fetched 2026-11-19 -->

# Evaluation & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [evaluation/README.md](evaluation/README.md)
- [evaluation/evaluate_ceval.py](evaluation/evaluate_ceval.py)

</details>



This document describes the evaluation methodology, benchmark datasets, and performance results for ChatGLM2-6B. The model is evaluated on multiple standardized benchmarks covering English comprehension (MMLU), Chinese comprehension (C-Eval), mathematical reasoning (GSM8K), and complex reasoning (BBH). This page also covers inference performance metrics and the impact of quantization on accuracy.

For information about fine-tuning the model, see [Fine-Tuning](#4). For deployment configurations that affect inference performance, see [Hardware Deployment Configurations](#3.4).

---

## Evaluation Pipeline Overview

```mermaid
graph TB
    subgraph "Benchmark Datasets"
        MMLU["MMLU Dataset<br/>(English comprehension)"]
        CEval["C-Eval Dataset<br/>(Chinese comprehension)"]
        GSM8K["GSM8K Dataset<br/>(Math reasoning)"]
        BBH["BBH Dataset<br/>(Complex reasoning)"]
    end
    
    subgraph "Model Variants Under Test"
        BaseModel["ChatGLM2-6B (base)<br/>few-shot answer-only"]
        ChatModel["ChatGLM2-6B (chat)<br/>zero-shot CoT"]
        QuantModel["ChatGLM2-6B INT4<br/>quantized version"]
    end
    
    subgraph "Evaluation Scripts"
        CEvalScript["evaluate_ceval.py<br/>Two-pass prediction"]
        InternalFramework["Internal parallel<br/>testing framework"]
    end
    
    subgraph "Results & Metrics"
        AccuracyMetrics["Accuracy Scores<br/>Per-subject breakdown"]
        InferenceMetrics["Inference Speed<br/>tokens/s"]
        MemoryMetrics["Memory Usage<br/>VRAM requirements"]
        QuantImpact["Quantization Impact<br/>Accuracy degradation"]
    end
    
    MMLU --> InternalFramework
    GSM8K --> InternalFramework
    BBH --> InternalFramework
    CEval --> CEvalScript
    
    BaseModel --> InternalFramework
    ChatModel --> InternalFramework
    BaseModel --> CEvalScript
    ChatModel --> CEvalScript
    QuantModel --> CEvalScript
    
    InternalFramework --> AccuracyMetrics
    CEvalScript --> AccuracyMetrics
    
    BaseModel --> InferenceMetrics
    ChatModel --> InferenceMetrics
    
    QuantModel --> MemoryMetrics
    QuantModel --> QuantImpact
    
    style CEvalScript fill:#f0f0f0,stroke:#333,stroke-width:2px
    style AccuracyMetrics fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:69-149](), [evaluation/README.md:1-10](), [evaluation/evaluate_ceval.py:1-60]()

---

## 5.1 C-Eval Benchmark

C-Eval is a comprehensive Chinese evaluation benchmark with multiple-choice questions across various subjects. The repository provides a complete evaluation script at [evaluation/evaluate_ceval.py]() that implements a two-pass prediction methodology.

### Dataset Setup

The C-Eval dataset must be downloaded from [Tsinghua Cloud](https://cloud.tsinghua.edu.cn/f/e84444333b6d434ea7b0) and extracted to the `evaluation/` directory. The dataset structure follows the pattern `./CEval/val/**/*.jsonl` for validation set and `./CEval/test/**/*.jsonl` for test set.

**Sources:** [evaluation/README.md:1-2]()

### Two-Pass Prediction Methodology

```mermaid
graph LR
    subgraph "Input Processing"
        Dataset["JSONL Dataset<br/>inputs_pretokenized + label"]
        DataLoader["torch.utils.data.DataLoader<br/>batch_size=8"]
    end
    
    subgraph "First Pass: Generation"
        BuildPrompt1["build_prompt()<br/>[Round 1] format"]
        Tokenizer1["AutoTokenizer<br/>padding, truncation<br/>max_length=2048"]
        Generate["model.generate()<br/>do_sample=False<br/>max_new_tokens=512"]
        IntermediateOutput["Intermediate response<br/>Chain-of-Thought reasoning"]
    end
    
    subgraph "Second Pass: Extraction"
        ExtractionPrompt["extraction_prompt<br/>'综上所述，ABCD中正确的选项是：'"]
        BuildPrompt2["build_prompt()<br/>text + intermediate + extraction"]
        Tokenizer2["AutoTokenizer<br/>padding, truncation"]
        ModelForward["model(**inputs)<br/>return_last_logit=True"]
        LogitExtract["Extract logits for<br/>choice_tokens [A,B,C,D]"]
    end
    
    subgraph "Result Calculation"
        ArgMax["logits.argmax(dim=-1)<br/>Select highest prob choice"]
        Compare["Compare with<br/>batch['label']"]
        Accuracy["Calculate accuracy<br/>correct / len(dataset)"]
    end
    
    Dataset --> DataLoader
    DataLoader --> BuildPrompt1
    BuildPrompt1 --> Tokenizer1
    Tokenizer1 --> Generate
    Generate --> IntermediateOutput
    
    IntermediateOutput --> ExtractionPrompt
    ExtractionPrompt --> BuildPrompt2
    BuildPrompt2 --> Tokenizer2
    Tokenizer2 --> ModelForward
    ModelForward --> LogitExtract
    
    LogitExtract --> ArgMax
    ArgMax --> Compare
    Compare --> Accuracy
    
    style Generate fill:#f0f0f0,stroke:#333,stroke-width:2px
    style ModelForward fill:#f0f0f0,stroke:#333,stroke-width:2px
    style Accuracy fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Sources:** [evaluation/evaluate_ceval.py:17-50]()

### Implementation Details

The C-Eval evaluation script implements the following key components:

**Model and Tokenizer Initialization:**
```python
tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True).bfloat16().cuda()
```
[evaluation/evaluate_ceval.py:10-11]()

**Choice Token Mapping:**
The script pre-encodes the choice tokens (A, B, C, D) to extract their logits during the second pass:
```python
choices = ["A", "B", "C", "D"]
choice_tokens = [tokenizer.encode(choice, add_special_tokens=False)[0] for choice in choices]
```
[evaluation/evaluate_ceval.py:13-14]()

**Prompt Building:**
The `build_prompt()` function formats questions in the ChatGLM2 dialogue format:
```python
def build_prompt(text):
    return "[Round {}]\n\n问：{}\n\n答：".format(1, text)
```
[evaluation/evaluate_ceval.py:17-18]()

**Two-Pass Process:**

1. **First Pass** - Generate reasoning [evaluation/evaluate_ceval.py:36-41]():
   - Model generates intermediate reasoning (max 512 tokens)
   - Uses `model.generate()` with `do_sample=False` for deterministic output

2. **Second Pass** - Extract answer [evaluation/evaluate_ceval.py:42-49]():
   - Appends extraction prompt: `'综上所述，ABCD中正确的选项是：'`
   - Uses `model(**inputs, return_last_logit=True)` to get final logits
   - Extracts logits only for the four choice tokens
   - Selects answer with highest probability via `argmax`

**Batch Processing:**
The script processes data in batches of 8 using `torch.utils.data.DataLoader` [evaluation/evaluate_ceval.py:31-32]() for efficient GPU utilization.

**Result Aggregation:**
Accuracy is calculated per-subject (each JSONL file) and then aggregated across all subjects weighted by dataset size [evaluation/evaluate_ceval.py:56-60]().

**Sources:** [evaluation/evaluate_ceval.py:10-60]()

### Running C-Eval Evaluation

To execute the C-Eval benchmark:

```bash
cd evaluation
python evaluate_ceval.py
```

The script outputs per-subject accuracy for each file in the validation set, followed by the overall weighted accuracy. To evaluate on the test set instead, modify the glob pattern from `./CEval/val/**/*.jsonl` to `./CEval/test/**/*.jsonl` [evaluation/README.md:8]().

**Note:** Official results use an internal parallel testing framework and may show slight variations from this script [evaluation/README.md:10]().

**Sources:** [evaluation/README.md:1-10]()

---

## 5.2 Performance Metrics & Results

This section presents comprehensive benchmark results across four major evaluation datasets, along with inference performance metrics and quantization impact analysis.

### Benchmark Results Overview

ChatGLM2-6B demonstrates significant improvements over the first-generation ChatGLM-6B model across all benchmarks:

| Improvement | MMLU | C-Eval | GSM8K | BBH |
|------------|------|--------|-------|-----|
| **Absolute Gain** | +23% | +33% | +571% | +60% |
| **Relative Improvement** | 56.6% better | 84.9% better | 11.8x better | 3.2x better |

**Sources:** [README.md:38]()

### MMLU (Massive Multitask Language Understanding)

MMLU evaluates English comprehension across STEM, Social Sciences, Humanities, and other domains.

| Model | Average | STEM | Social Sciences | Humanities | Others |
|-------|---------|------|-----------------|------------|--------|
| ChatGLM-6B | 40.63 | 33.89 | 44.84 | 39.02 | 45.71 |
| ChatGLM2-6B (base) | **47.86** | 41.20 | 54.44 | 43.66 | 54.46 |
| ChatGLM2-6B | 45.46 | 40.06 | 51.61 | 41.23 | 51.24 |
| ChatGLM2-12B (base) | **56.18** | 48.18 | 65.13 | 52.58 | 60.93 |
| ChatGLM2-12B | 52.13 | 47.00 | 61.00 | 46.10 | 56.05 |

**Evaluation Methodology:**
- **Chat models**: Zero-shot Chain-of-Thought (CoT)
- **Base models**: Few-shot answer-only

**Sources:** [README.md:72-82](), [README_EN.md:63-71]()

### C-Eval (Chinese Evaluation)

C-Eval measures Chinese language comprehension across multiple academic subjects.

| Model | Average | STEM | Social Sciences | Humanities | Others |
|-------|---------|------|-----------------|------------|--------|
| ChatGLM-6B | 38.9 | 33.3 | 48.3 | 41.3 | 38.0 |
| ChatGLM2-6B (base) | **51.7** | 48.6 | 60.5 | 51.3 | 49.8 |
| ChatGLM2-6B | 50.1 | 46.4 | 60.4 | 50.6 | 46.9 |
| ChatGLM2-12B (base) | **61.6** | 55.4 | 73.7 | 64.2 | 59.4 |
| ChatGLM2-12B | 57.0 | 52.1 | 69.3 | 58.5 | 53.2 |

**Evaluation Methodology:**
- **Chat models**: Zero-shot CoT
- **Base models**: Few-shot answer-only
- **Implementation**: [evaluation/evaluate_ceval.py]() with two-pass prediction

**Sources:** [README.md:84-94](), [README_EN.md:73-81]()

### GSM8K (Grade School Math)

GSM8K evaluates mathematical reasoning capabilities on grade-school level problems.

| Model | Accuracy | Accuracy (Chinese)* |
|-------|----------|---------------------|
| ChatGLM-6B | 4.82% | 5.85% |
| ChatGLM2-6B (base) | **32.37%** | 28.95% |
| ChatGLM2-6B | 28.05% | 20.45% |
| ChatGLM2-12B (base) | **40.94%** | 42.71% |
| ChatGLM2-12B | 38.13% | 23.43% |

**Evaluation Methodology:**
- All models use few-shot CoT
- CoT prompts from [arXiv:2201.11903](http://arxiv.org/abs/2201.11903)
- *Chinese version: 500 translated questions with manual verification

**Sources:** [README.md:96-108](), [README_EN.md:83-92]()

### BBH (BIG-Bench Hard)

BBH tests complex reasoning across challenging tasks from the BIG-Bench benchmark.

| Model | Accuracy |
|-------|----------|
| ChatGLM-6B | 18.73% |
| ChatGLM2-6B (base) | **33.68%** |
| ChatGLM2-6B | 30.00% |
| ChatGLM2-12B (base) | 36.02% |
| ChatGLM2-12B | **39.98%** |

**Evaluation Methodology:**
- All models use few-shot CoT
- CoT prompts from [BIG-Bench-Hard repository](https://github.com/suzgunmirac/BIG-Bench-Hard/tree/main/cot-prompts)

**Sources:** [README.md:111-121](), [README_EN.md:95-103]()

### Inference Performance

ChatGLM2-6B uses Multi-Query Attention to significantly improve generation speed:

| Model | Inference Speed (characters/s) | Speedup |
|-------|-------------------------------|---------|
| ChatGLM-6B | 31.49 | Baseline |
| ChatGLM2-6B | **44.62** | **+42%** |

**Test Configuration:**
- Official implementation
- `batch_size = 1`, `max_length = 2048`, `bf16` precision
- Hardware: A100-SXM4-80G
- Software: PyTorch 2.0.1

**Multi-Query Attention Benefits:**
1. **Speed**: 42% faster token generation [README.md:124-131]()
2. **Memory**: Reduced KV Cache VRAM during generation
3. **Context Length**: INT4 quantization supports 8K+ token dialogues vs 1K in ChatGLM-6B [README.md:133]()

**Sources:** [README.md:123-133](), [README_EN.md:105-116]()

### Memory Requirements by Quantization Level

```mermaid
graph TB
    subgraph "Memory Requirements"
        FP16["FP16/BF16 Precision"]
        INT8["INT8 Quantization"]
        INT4["INT4 Quantization"]
    end
    
    subgraph "Encoding Phase (2048 tokens)"
        FP16_Enc["13.1 GB VRAM"]
        INT8_Enc["8.2 GB VRAM"]
        INT4_Enc["5.5 GB VRAM"]
    end
    
    subgraph "Generation Phase (8192 tokens)"
        FP16_Gen["12.8 GB VRAM"]
        INT8_Gen["8.1 GB VRAM"]
        INT4_Gen["5.1 GB VRAM"]
    end
    
    subgraph "Hardware Compatibility"
        HighEnd["High-end GPU<br/>RTX 3090, A100"]
        MidRange["Mid-range GPU<br/>RTX 3060 Ti"]
        Consumer["Consumer GPU<br/>RTX 3050, GTX 1660"]
        CPUMode["CPU Mode<br/>16GB RAM + openmp"]
    end
    
    FP16 --> FP16_Enc
    INT8 --> INT8_Enc
    INT4 --> INT4_Enc
    
    FP16 --> FP16_Gen
    INT8 --> INT8_Gen
    INT4 --> INT4_Gen
    
    FP16_Enc --> HighEnd
    INT8_Enc --> MidRange
    INT4_Enc --> Consumer
    INT4_Enc --> CPUMode
    
    style INT4_Enc fill:#f0f0f0,stroke:#333,stroke-width:2px
    style INT4_Gen fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Requirements Table:**

| **Quantization** | **Encoding 2048 Tokens** | **Generating 8192 Tokens** |
|-----------------|-------------------------|---------------------------|
| FP16 / BF16 | 13.1 GB | 12.8 GB |
| INT8 | 8.2 GB | 8.1 GB |
| INT4 | 5.5 GB | 5.1 GB |

**Note:** These figures assume PyTorch 2.0+ with `torch.nn.functional.scaled_dot_product_attention`. Older PyTorch versions fall back to naive attention implementation with higher memory usage [README.md:141]().

**Sources:** [README.md:135-141](), [README_EN.md:118-124]()

### Quantization Impact on Accuracy

Quantization reduces memory requirements with minimal performance degradation:

| Quantization Level | MMLU Accuracy | C-Eval Dev Accuracy | Accuracy Loss |
|-------------------|---------------|---------------------|---------------|
| BF16 (baseline) | 45.47% | 53.57% | - |
| INT4 | 43.13% | 50.30% | **-5.1% MMLU / -6.1% C-Eval** |

**Analysis:**
- INT4 quantization causes approximately **1.5-2% absolute accuracy loss**
- Relative performance degradation: ~5% on MMLU, ~6% on C-Eval
- Trade-off enables deployment on consumer hardware (6GB VRAM vs 13GB)

The model "remains capable of natural and fluent generation even under 4-bit quantization" [README.md:313](), making INT4 a practical choice for resource-constrained deployments.

**Sources:** [README.md:143-149](), [README_EN.md:126-131]()

### Causal Mask and KV Cache Optimization

ChatGLM2-6B employs Causal Mask during dialogue training, enabling KV Cache reuse across conversation turns. This optimization dramatically extends the maximum dialogue length on limited VRAM:

| Model | Quantization | Max Generation (6GB VRAM) |
|-------|--------------|--------------------------|
| ChatGLM-6B | INT4 | 1,119 characters (OOM) |
| ChatGLM2-6B | INT4 | **8,192+ characters** |

The 7.3x improvement comes from Multi-Query Attention reducing KV Cache size and Causal Mask enabling cache reuse [README.md:133]().

**Sources:** [README.md:133-134](), [README_EN.md:116-117]()

---

### Summary: Performance Improvements

ChatGLM2-6B delivers substantial improvements across all evaluation dimensions:

**Accuracy Benchmarks:**
- MMLU: 40.63% → 45.46% (+11.9% relative)
- C-Eval: 38.9% → 50.1% (+28.8% relative)
- GSM8K: 4.82% → 28.05% (+481.7% relative)
- BBH: 18.73% → 30.00% (+60.2% relative)

**Inference Efficiency:**
- Speed: +42% tokens/s
- Memory: 13GB → 5.5GB (INT4)
- Context: 1K → 8K+ characters (INT4 @ 6GB)

**Sources:** [README.md:38-149](), [README_EN.md:37-131]()

---

