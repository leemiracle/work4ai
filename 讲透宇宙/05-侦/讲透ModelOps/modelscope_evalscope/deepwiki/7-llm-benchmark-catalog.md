<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 7 LLM Benchmark Catalog · fetched 2026-11-28 -->

# LLM Benchmark Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/supported_dataset/llm.md](docs/en/get_started/supported_dataset/llm.md)
- [docs/en/get_started/supported_dataset/vlm.md](docs/en/get_started/supported_dataset/vlm.md)
- [docs/zh/get_started/supported_dataset/llm.md](docs/zh/get_started/supported_dataset/llm.md)
- [docs/zh/get_started/supported_dataset/vlm.md](docs/zh/get_started/supported_dataset/vlm.md)
- [evalscope/benchmarks/arc/arc_adapter.py](evalscope/benchmarks/arc/arc_adapter.py)
- [evalscope/benchmarks/bbh/bbh_adapter.py](evalscope/benchmarks/bbh/bbh_adapter.py)
- [evalscope/benchmarks/ceval/ceval_adapter.py](evalscope/benchmarks/ceval/ceval_adapter.py)
- [evalscope/benchmarks/cmmlu/cmmlu_adapter.py](evalscope/benchmarks/cmmlu/cmmlu_adapter.py)
- [evalscope/benchmarks/competition_math/competition_math_adapter.py](evalscope/benchmarks/competition_math/competition_math_adapter.py)
- [evalscope/benchmarks/gsm8k/gsm8k_adapter.py](evalscope/benchmarks/gsm8k/gsm8k_adapter.py)
- [evalscope/benchmarks/hellaswag/hellaswag_adapter.py](evalscope/benchmarks/hellaswag/hellaswag_adapter.py)
- [evalscope/benchmarks/math_500/math_500_adapter.py](evalscope/benchmarks/math_500/math_500_adapter.py)
- [evalscope/benchmarks/mmlu/mmlu_adapter.py](evalscope/benchmarks/mmlu/mmlu_adapter.py)
- [evalscope/benchmarks/mmlu_pro/mmlu_pro_adapter.py](evalscope/benchmarks/mmlu_pro/mmlu_pro_adapter.py)
- [evalscope/benchmarks/mmlu_redux/mmlu_redux_adapter.py](evalscope/benchmarks/mmlu_redux/mmlu_redux_adapter.py)
- [evalscope/benchmarks/musr/musr_adapter.py](evalscope/benchmarks/musr/musr_adapter.py)
- [evalscope/benchmarks/race/race_adapter.py](evalscope/benchmarks/race/race_adapter.py)
- [tests/benchmark/test_eval.py](tests/benchmark/test_eval.py)
- [tests/benchmark/test_vlm.py](tests/benchmark/test_vlm.py)

</details>



EvalScope provides a comprehensive catalog of 60+ built-in LLM benchmarks for evaluating large language models across diverse capabilities. These benchmarks are organized by task category: knowledge assessment, reasoning, coding, function calling, instruction following, and specialized tasks. Each benchmark is implemented via the `DataAdapter` system, providing standardized interfaces for dataset loading, inference, and scoring.

## Benchmark Organization by Task Category

The following diagram maps high-level task categories to specific code entities and benchmark implementations.

**Benchmark Capability Mapping**

```mermaid
graph TB
    subgraph "Knowledge & MCQ"
        MMLU["MMLUAdapter<br/>evalscope/benchmarks/mmlu/"]
        CEVAL["CEVALAdapter<br/>evalscope/benchmarks/ceval/"]
        ARC["ARCAdapter<br/>evalscope/benchmarks/arc/"]
        KINA["KINA (Metadata)<br/>evalscope/benchmarks/kina/"]
    end
    
    subgraph "Reasoning & Math"
        GSM8K["GSM8KAdapter<br/>evalscope/benchmarks/gsm8k/"]
        MATH500["MATH500Adapter<br/>evalscope/benchmarks/math_500/"]
        CompMath["CompetitionMathAdapter<br/>evalscope/benchmarks/competition_math/"]
        AIME["AIME (Test cases)<br/>tests/benchmark/test_eval.py"]
    end
    
    subgraph "Code & Tools"
        HumanEval["HumanevalAdapter<br/>evalscope/benchmarks/humaneval/"]
        BFCL["BFCLAdapter<br/>evalscope/benchmarks/bfcl/"]
        MBPP["MBPPAdapter<br/>evalscope/benchmarks/mbpp/"]
        BigCode["BigCodeBench (Metadata)<br/>docs/en/get_started/supported_dataset/llm.md"]
    end
    
    subgraph "Instruction Following"
        IFEval["IFEvalAdapter<br/>evalscope/benchmarks/ifeval/"]
        IFBench["IFBenchAdapter<br/>evalscope/benchmarks/ifbench/"]
        MultiIF["MultiIFAdapter<br/>evalscope/benchmarks/multi_if/"]
    end

    subgraph "Specialized"
        Needle["NeedleHaystackAdapter<br/>evalscope/benchmarks/needle_haystack/"]
        GeneralQA["GeneralQAAdapter<br/>evalscope/benchmarks/general_qa/"]
        ArXivRoll["ArxivRollBench (Metadata)<br/>docs/en/get_started/supported_dataset/llm.md"]
    end
```

Sources: [docs/en/get_started/supported_dataset/llm.md:1-100](), [evalscope/benchmarks/mmlu/mmlu_adapter.py:114-114](), [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:76-76](), [evalscope/benchmarks/competition_math/competition_math_adapter.py:78-78](), [tests/benchmark/test_eval.py:144-155]()

## Supported Benchmarks by Category

### Knowledge Benchmarks
These evaluate acquired knowledge across STEM, humanities, and social sciences, typically using multiple-choice questions. They utilize the `MultiChoiceAdapter` which handles standard MCQ prompt formatting and `acc` (accuracy) calculation.

*   **Key Benchmarks:** `mmlu`, `ceval`, `cmmlu`, `mmlu_pro`, `gpqa_diamond`, `arc`, `kina`, `iquiz`.
*   **Configuration:** Supports `subset_list` for subject selection and `few_shot_num` for in-context learning.
*   **For details, see [Knowledge Benchmarks](#7.1).**

Sources: [evalscope/benchmarks/mmlu/mmlu_adapter.py:73-112](), [evalscope/benchmarks/ceval/ceval_adapter.py:83-125](), [tests/benchmark/test_eval.py:83-132](), [docs/en/get_started/supported_dataset/llm.md:73-73]()

### Reasoning Benchmarks
Focuses on multi-step logical and mathematical reasoning. These benchmarks often use Chain-of-Thought (CoT) prompting and require numerical answer extraction via the `math_parser`.

*   **Key Benchmarks:** `gsm8k`, `math_500`, `competition_math`, `aime24`, `aime25`, `aime26`, `bbh`, `arc_agi_2`, `olympiad_bench`.
*   **Metrics:** Primarily `acc` with `numeric=True` for equivalence checking.
*   **For details, see [Reasoning Benchmarks](#7.2).**

Sources: [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:55-74](), [evalscope/benchmarks/competition_math/competition_math_adapter.py:31-76](), [tests/benchmark/test_eval.py:135-162](), [docs/en/get_started/supported_dataset/llm.md:17-17]()

### Code Benchmarks
Evaluates the model's ability to generate functional code. These benchmarks frequently leverage `Pass@k` metrics and can be integrated with secure sandbox execution environments.

*   **Key Benchmarks:** `humaneval`, `mbpp`, `live_code_bench`, `humaneval_plus`, `bigcodebench`, `scicode`.
*   **Execution:** Supports `sandbox_config` to run generated code in isolated environments like Docker.
*   **For details, see [Code Benchmarks](#7.3).**

Sources: [docs/en/get_started/supported_dataset/llm.md:26-27](), [docs/en/get_started/supported_dataset/llm.md:65-66](), [tests/benchmark/test_eval.py:331-348]()

### Function Calling Benchmarks
Tests the model's ability to output structured API calls and interact with external tools. This requires the model to follow specific schemas (e.g., JSON) and often involves multi-turn interactions.

*   **Key Benchmarks:** `bfcl` (v3/v4), `tool_bench`, `acebench`, `generalfc`.
*   **Special Params:** `is_fc_model=True` in `dataset_args` to enable native function-calling modes.
*   **For details, see [Function Calling Benchmarks](#7.4).**

Sources: [docs/en/get_started/supported_dataset/llm.md:8-8](), [tests/benchmark/test_eval.py:354-387](), [docs/en/get_started/supported_dataset/llm.md:54-54]()

### Instruction Following Benchmarks
Measures how strictly a model adheres to complex formatting or constraint instructions (e.g., "Answer in exactly 3 paragraphs", "Do not use the word 'the'").

*   **Key Benchmarks:** `ifeval`, `ifbench`, `multi_if`, `alpaca_eval`, `arena_hard`.
*   **Verification:** Uses specialized instruction verification systems to verify constraints.
*   **For details, see [Instruction Following Benchmarks](#7.5).**

Sources: [docs/en/get_started/supported_dataset/llm.md:67-68](), [tests/benchmark/test_eval.py:293-312](), [docs/en/get_started/supported_dataset/llm.md:13-18]()

### Specialized LLM Benchmarks
Covers niche capabilities such as long-context retrieval, multilingual reasoning, medical knowledge, and NER.

*   **Key Benchmarks:** 
    *   **Long Context:** `needle_haystack`, `openai_mrcr`, `longbench_v2`, `longmemeval`, `locomo`.
    *   **NER:** `conll2003`, `anat_em`, `bc5cdr`, `fin_ner`.
    *   **Multilingual:** `mgsm`, `mmmlu`, `wmt21`.
    *   **Domain Specific:** `health_bench`, `arxivrollbench`, `simpleqa`.
*   **For details, see [Specialized LLM Benchmarks](#7.6).**

Sources: [docs/en/get_started/supported_dataset/llm.md:75-78](), [docs/en/get_started/supported_dataset/llm.md:15-25](), [tests/benchmark/test_eval.py:71-75](), [docs/en/get_started/supported_dataset/llm.md:20-21]()

### Agent Benchmarks
Evaluates models in agentic scenarios requiring multi-turn planning, tool usage, and environment interaction.

*   **Key Benchmarks:** `gaia`, `tau_bench` (tau1/2/3), `swe_bench`, `terminal_bench`, `skills_bench`, `widesearch`.
*   **For details, see [Agent Benchmarks](#7.7).**

Sources: [docs/en/get_started/supported_dataset/llm.md:8-10](), [docs/en/get_started/supported_dataset/llm.md:111-125]()

## Adapter Discovery and Registration

All benchmarks are registered in a global registry using the `@register_benchmark` decorator. The system uses `BenchmarkMeta` to store metadata about each benchmark.

**Benchmark Discovery Flow**

```mermaid
graph LR
    TaskConfig["TaskConfig<br/>datasets=['mmlu']"] --> Registry["register_benchmark<br/>evalscope/api/registry.py"]
    Registry --> Meta["BenchmarkMeta<br/>evalscope/api/benchmark.py"]
    Meta --> Adapter["MMLUAdapter Instance<br/>evalscope/benchmarks/mmlu/"]
    Adapter --> Sample["Sample Object<br/>evalscope/api/dataset.py"]
```

**Registration Example:**
Benchmarks are registered with their specific metadata including default metrics and templates. For instance, `MMLUAdapter` is registered with 5-shot defaults and `acc` metric [evalscope/benchmarks/mmlu/mmlu_adapter.py:73-112](). `CompetitionMathAdapter` registers with 4-shot and `math_parser` integration [evalscope/benchmarks/competition_math/competition_math_adapter.py:31-76]().

Sources: [evalscope/benchmarks/mmlu/mmlu_adapter.py:73-112](), [evalscope/benchmarks/competition_math/competition_math_adapter.py:31-76]()

## Configuration Examples

### Basic Multi-Dataset Evaluation
```python
from evalscope.run import run_task

# Run evaluation on multiple datasets
run_task(
    model='qwen3-max',
    datasets=['mmlu', 'gsm8k'],
    dataset_args={
        'mmlu': {'subset_list': ['computer_security'], 'few_shot_num': 0},
        'gsm8k': {'few_shot_num': 0}
    },
    limit=5
)
```
Sources: [tests/benchmark/test_eval.py:53-89](), [tests/benchmark/test_eval.py:22-49]()

### Aggregation with Pass@k and Vote@k
EvalScope supports advanced aggregation strategies for reasoning and coding tasks.
```python
dataset_args = {
    'gsm8k': {
        'few_shot_num': 0,
        'aggregation': 'mean_and_vote_at_k', # Or 'mean_and_pass_at_k'
    }
}
# Execute with repeats=5 to calculate Vote@k or Pass@k
```
Sources: [tests/benchmark/test_eval.py:60-69]()

---

