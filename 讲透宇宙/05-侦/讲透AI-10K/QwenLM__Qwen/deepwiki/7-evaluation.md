<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen · page 7 Evaluation · fetched 2026-11-19 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/performance.png](assets/performance.png)
- [eval/EVALUATION.md](eval/EVALUATION.md)
- [eval/evaluate_plugin.py](eval/evaluate_plugin.py)
- [tech_memo.md](tech_memo.md)

</details>



This document provides an overview of the evaluation methods, benchmarks, and scripts used to assess the performance of Qwen models. It covers the evaluation categories, specific benchmarks used, how to reproduce evaluation results, and a summary of benchmark performance metrics.

For information about benchmark results across different model sizes, see [Benchmark Results](#7.1).

## 1. Evaluation Categories and Benchmarks

Qwen models are evaluated across multiple capability categories to provide a comprehensive assessment of their performance. These categories target different aspects of language model capabilities ranging from world knowledge to tool usage.

```mermaid
flowchart TD
    Evaluation["Evaluation Categories"] --> WK["World Knowledge"]
    Evaluation --> Coding["Coding Ability"]
    Evaluation --> Math["Mathematical Reasoning"]
    Evaluation --> NLP["Natural Language Processing"]
    Evaluation --> LCU["Long Context Understanding"]
    Evaluation --> Tool["Tool Usage"]
    
    WK --> CEVAL["C-Eval\n(Chinese Knowledge)"]
    WK --> MMLU["MMLU\n(English Knowledge)"]
    WK --> CMMLU["CMMLU\n(Chinese Knowledge)"]
    
    Coding --> HE["HumanEval\n(Python Code Generation)"]
    
    Math --> GSM8K["GSM8K\n(Grade School Math)"]
    
    NLP --> WMT["WMT22\n(Translation)"]
    
    LCU --> PPL["Perplexity on arXiv\n(Long Document Modeling)"]
    
    Tool --> RP["ReAct Prompting\n(Tool Selection & Use)"]
    Tool --> HFA["HuggingFace Agent\n(Tool Integration)"]
```

Sources: [tech_memo.md:74-206](), [eval/EVALUATION.md:1-98]()

### 1.1 World Knowledge Benchmarks

World knowledge benchmarks evaluate a model's ability to answer questions across diverse subject areas:

- **C-Eval**: Chinese language evaluation benchmark covering 52 subjects in humanities, social sciences, STEM, and other specialties
- **MMLU (Massive Multitask Language Understanding)**: English benchmark covering 57 subtasks in various academic fields and difficulty levels
- **CMMLU**: Comprehensive Chinese benchmark similar to MMLU but focused on Chinese cultural context

### 1.2 Coding Benchmarks

Coding benchmarks assess a model's ability to generate functional code:

- **HumanEval**: Tests functional correctness of generated Python code by having the model complete function implementations

### 1.3 Mathematical Reasoning Benchmarks

Mathematical reasoning benchmarks test a model's capability to solve mathematical problems:

- **GSM8K (Grade School Math 8K)**: Collection of grade school math word problems requiring multi-step reasoning

### 1.4 Natural Language Processing Benchmarks

NLP benchmarks evaluate core language processing abilities:

- **WMT22**: Translation benchmark for Chinese to English (zh-en) and English to Chinese (en-zh)

### 1.5 Long Context Understanding

Long context understanding benchmarks measure a model's ability to handle extended text:

- **Perplexity on arXiv**: Tests how well models can process and understand academic papers with long contexts

### 1.6 Tool Usage Benchmarks

Tool usage benchmarks assess a model's ability to interact with external tools:

- **ReAct Prompting**: Evaluates model's ability to select and use appropriate tools through reasoning and acting
- **HuggingFace Agent**: Tests model performance as an agent integrated with HuggingFace's tool ecosystem

Sources: [tech_memo.md:74-326]()

## 2. Evaluation Methodology

The evaluation methodology varies by benchmark type and evaluation objective. Here's how different aspects are evaluated:

```mermaid
flowchart TD
    Method["Evaluation Methodologies"] --> ShCmpl["Shot Complexity"]
    Method --> Metrics["Evaluation Metrics"]
    Method --> Setup["Evaluation Setup"]
    
    ShCmpl --> ZS["Zero-shot\n(No examples)"]
    ShCmpl --> FS["Few-shot\n(With examples)"]
    
    Metrics --> Acc["Accuracy\n(Classification Tasks)"]
    Metrics --> BLEU["BLEU Score\n(Translation)"]
    Metrics --> Pass["Pass@1\n(Coding)"]
    Metrics --> PPL["Perplexity\n(Language Modeling)"]
    Metrics --> Rouge["Rouge-L\n(Tool Input Quality)"]
    
    Setup --> PC["Parameter Count Comparison\n(7B vs. others)"]
    Setup --> Base["Base vs. Chat Models"]
    Setup --> SS["Score Segmentation\n(By Domain)"]
```

### 2.1 Shot Complexity

Evaluations are conducted in different shot settings:

- **Zero-shot**: The model receives only the question without examples
- **Few-shot**: The model is provided with a few examples (e.g., 5-shot for C-Eval, 8-shot for GSM8K) before being asked to solve the problem

### 2.2 Evaluation Metrics

Different metrics are used depending on the task:

- **Accuracy**: Percentage of correct answers (used for C-Eval, MMLU, CMMLU, GSM8K)
- **Pass@1**: Percentage of coding solutions that pass all test cases (used for HumanEval)
- **BLEU**: Score for translation quality (used for WMT22)
- **Perplexity (PPL)**: Measures how well a model predicts text (used for long context understanding)
- **Rouge-L**: Measures the quality of generated tool inputs against reference inputs

### 2.3 Tool Usage Evaluation

Tool usage evaluation employs specialized methodologies:

- **Tool Selection Accuracy**: Measures whether the model selects the correct tool
- **Tool Input Quality**: Evaluates the reasonableness of parameters using Rouge-L scores
- **False Positive Error Rate**: Measures when a model incorrectly invokes a tool when it shouldn't

Sources: [tech_memo.md:74-326](), [eval/evaluate_plugin.py:18-115]()

## 3. Evaluation Scripts

The repository provides scripts to reproduce evaluation results across different benchmarks. These scripts handle dataset preparation, model evaluation, and result calculation.

```mermaid
flowchart LR
    Scripts["Evaluation Scripts"] --> CEVAL["evaluate_ceval.py\nevaluate_chat_ceval.py"]
    Scripts --> MMLU["evaluate_mmlu.py\nevaluate_chat_mmlu.py"]
    Scripts --> CMMLU["evaluate_cmmlu.py"]
    Scripts --> HE["evaluate_humaneval.py\nevaluate_chat_humaneval.py"]
    Scripts --> GSM8K["evaluate_gsm8k.py\nevaluate_chat_gsm8k.py"]
    Scripts --> Tool["evaluate_plugin.py"]
    
    CEVAL --> CEVALData["C-Eval Dataset"]
    MMLU --> MMLUData["MMLU Dataset"]
    CMMLU --> CMMLUData["CMMLU Dataset"]
    HE --> HEData["HumanEval Dataset"]
    GSM8K --> GSM8KData["GSM8K Dataset"]
    Tool --> ToolData["Plugin Evaluation Dataset"]
    
    CEVALData --> CEVALRes["C-Eval Results"]
    MMLUData --> MMLURes["MMLU Results"]
    CMMLUData --> CMMLURes["CMMLU Results"]
    HEData --> HERes["HumanEval Results"]
    GSM8KData --> GSM8KRes["GSM8K Results"]
    ToolData --> ToolRes["Tool Usage Results"]
```

### 3.1 Running Evaluation Scripts

The evaluation scripts follow a similar pattern across benchmarks:

1. Download the benchmark dataset
2. Place it in the appropriate data directory
3. Run the evaluation script with the correct parameters
4. Interpret the results

For example, to evaluate on C-Eval:

```bash
wget https://huggingface.co/datasets/ceval/ceval-exam/resolve/main/ceval-exam.zip
mkdir data/ceval
mv ceval-exam.zip data/ceval
cd data/ceval; unzip ceval-exam.zip
cd ../../

# For base model
python evaluate_ceval.py -d data/ceval/

# For chat model
pip install thefuzz
python evaluate_chat_ceval.py -d data/ceval/
```

### 3.2 Tool Usage Evaluation Script

The tool usage evaluation script (`evaluate_plugin.py`) provides more specialized functionality:

- **ReAct Positive Test**: Evaluates if models correctly use tools when needed
- **ReAct Negative Test**: Checks if models avoid invoking tools when not required
- **HuggingFace Agent Test**: Assesses performance as a HuggingFace agent

It evaluates both tool selection accuracy and the quality of inputs provided to tools:

```bash
mkdir data;
cd data;
wget https://qianwen-res.oss-cn-beijing.aliyuncs.com/opensource_data/exam_plugin_v20231206/exam_plugin_v20231206_react_positive.jsonl;
wget https://qianwen-res.oss-cn-beijing.aliyuncs.com/opensource_data/exam_plugin_v20231206/exam_plugin_v20231206_react_negative.jsonl;
cd ..;
pip install json5;
pip install jsonlines;
pip install rouge_score;
python evaluate_plugin.py --eval-react-positive --eval-react-negative --eval-hfagent
```

Sources: [eval/EVALUATION.md:1-98](), [eval/evaluate_plugin.py:1-325]()

## 4. Benchmark Performance

Qwen models demonstrate strong performance across multiple benchmarks. Here is a summary of key performance highlights for the Qwen-7B model:

| Benchmark | Metric | Qwen-7B Score | Notes |
|-----------|--------|---------------|-------|
| C-Eval | Accuracy | 60.8% (validation) | 5-shot setting |
| C-Eval | Accuracy | 59.6% (test) | 5-shot setting |
| MMLU | Accuracy | 56.7% | 5-shot setting |
| HumanEval | Pass@1 | 24.4% | Zero-shot setting |
| GSM8K | Accuracy | 51.6% | 8-shot setting |
| WMT22 (zh-en) | BLEU | 24.3 | 5-shot setting |
| WMT22 (en-zh) | BLEU | 30.6 | 5-shot setting |
| arXiv | Perplexity | 3.58 (4K), 3.49 (8K) | With dynamic_ntk + logn + local_attn |

For Qwen-7B-Chat model:

| Benchmark | Metric | Qwen-7B-Chat Score | Notes |
|-----------|--------|-------------------|-------|
| C-Eval | Accuracy | 54.2% (validation) | Zero-shot setting |
| C-Eval | Accuracy | 54.6% (test) | Zero-shot setting |
| MMLU | Accuracy | 53.9% | Zero-shot setting |
| HumanEval | Pass@1 | 24.4% | Zero-shot setting |
| GSM8K | Accuracy | 41.1% (zero-shot), 43.5% (4-shot) | |
| Tool Selection | Accuracy | 99% | ReAct evaluation |
| Tool Input | Rouge-L | 0.89 | ReAct evaluation |
| False Positive Error | Rate | 9.7% | ReAct evaluation |
| HF Agent | Tool Selection | 90.74% | HuggingFace benchmark |
| HF Agent | Tool Used | 92.59% | HuggingFace benchmark |
| HF Agent | Code | 74.07% | HuggingFace benchmark |

These results demonstrate Qwen-7B's competitive performance against other models of similar size and even larger models in many tasks.

Sources: [tech_memo.md:74-335]()

## 5. Long Context Evaluation

Qwen models support extended context lengths beyond their training context window through training-free long-context inference techniques. These include:

- **NTK-aware interpolation** (dynamic_ntk)
- **LogN attention scaling** (logn)
- **Local window attention** (local_attn)

The impact of these techniques on perplexity across different sequence lengths:

| Model Configuration | 1024 | 2048 | 4096 | 8192 | 16384 |
|---------------------|------|------|------|------|-------|
| Qwen-7B (base) | 4.23 | 3.78 | 39.35 | 469.81 | 2645.09 |
| + dynamic_ntk | 4.23 | 3.78 | 3.59 | 3.66 | 5.71 |
| + dynamic_ntk + logn | 4.23 | 3.78 | 3.58 | 3.56 | 4.62 |
| + dynamic_ntk + logn + local_attn | 4.23 | 3.78 | 3.58 | 3.49 | 4.32 |

These results show that combining all three techniques enables effective processing of sequences up to 16K tokens while maintaining reasonable perplexity.

Sources: [tech_memo.md:184-208]()

## Summary

The evaluation of Qwen models involves comprehensive assessment across multiple capability dimensions using established benchmarks. The evaluation scripts provided in the repository allow for reproducing these results, while the benchmark performance shows Qwen-7B's competitiveness with other models, including larger ones.

For detailed exploration of specific benchmark results or to run evaluations on custom datasets, refer to the scripts in the `eval` directory and follow the instructions in `EVALUATION.md`.

Sources: [tech_memo.md:74-335](), [eval/EVALUATION.md:1-98]()

---

