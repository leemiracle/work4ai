<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-Math · page 5 Evaluation Framework · fetched 2026-11-18 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/README.md](evaluation/README.md)

</details>



## Purpose and Scope

The Evaluation Framework in Qwen2.5-Math provides a comprehensive system for assessing the mathematical reasoning capabilities of language models. This framework enables precise evaluation across multiple benchmarks, languages, and reasoning approaches. It includes standardized protocols for running evaluations, specialized metrics, and methods for answer extraction and normalization.

For specific evaluation methods like Greedy, Maj@k, and RM@k, see [Evaluation Methods](#5.1).
For information on how answers are processed, see [Answer Processing](#5.2).
For detailed instructions on running evaluations, see [Running Evaluations](#5.3).

Sources: [README.md:207-211](), [evaluation/README.md:12-49]()

## Framework Architecture

The evaluation framework consists of several interconnected components that work together to assess model performance on mathematical tasks.

```mermaid
graph TD
    A["Evaluation Framework"] --> B["Evaluation Scripts"]
    A --> C["Evaluation Methods"]
    A --> D["Answer Processing"]
    A --> E["Benchmarks"]

    B --> B1["eval.sh"]
    B --> B2["run_eval_qwen2_math.sh"]

    C --> C1["Greedy Decoding"]
    C --> C2["Majority Voting (Maj@k)"]
    C --> C3["Reward Model Ranking (RM@k)"]

    D --> D1["Answer Extraction"]
    D --> D2["String Normalization"]
    D --> D3["Evaluation Metrics"]

    E --> E1["English Benchmarks"]
    E --> E2["Chinese Benchmarks"]

    E1 --> E11["GSM8K"]
    E1 --> E12["MATH"]
    E1 --> E13["MMLU-STEM"]
    E1 --> E14["OlympiadBench"]
    E1 --> E15["AIME/AMC"]

    E2 --> E21["CMATH"]
    E2 --> E22["GaoKao Math"]
    E2 --> E23["CN Middle School 24"]

    style A stroke-width:2px
```

Sources: [README.md:160-205](), [evaluation/README.md:12-49]()

## Evaluation Workflow

The evaluation workflow demonstrates how a mathematical problem moves from input to evaluation.

```mermaid
flowchart LR
    A["Mathematical Problem"] --> B["Prompt Construction"]
    B --> C{"Reasoning Approach"}
    
    C -->|"Chain-of-Thought"| D["CoT Prompt Template"]
    C -->|"Tool-integrated"| E["TIR Prompt Template"]
    
    D --> F["Model Inference"]
    E --> F
    
    F --> G{"Sampling Strategy"}
    
    G -->|"Greedy"| H["Single Generation"]
    G -->|"Maj@k"| I["Multiple Generations"]
    G -->|"RM@k"| J["Multiple Generations"]
    
    H --> K["Answer Extraction"]
    I --> K
    J --> L["Reward Model Scoring"]
    L --> K
    
    K --> M["Answer Normalization"]
    M --> N["Compare with Ground Truth"]
    N --> O["Compute Metrics"]
    
    style A stroke-width:2px
    style O stroke-width:2px
```

Sources: [README.md:76-105](), [README.md:113-148]()

## Evaluation Methods

The framework implements three primary evaluation methods:

1. **Greedy Decoding**: Generates a single solution using deterministic greedy decoding.
2. **Majority Voting (Maj@k)**: Generates k solutions with temperature sampling and selects the most common answer.
3. **Reward Model Ranking (RM@k)**: Generates k solutions with temperature sampling and selects the answer with the highest reward score.

```mermaid
flowchart TD
    A["Model Inference"] --> B["Generate Solutions"]
    
    B --> C["Greedy Decoding"]
    B --> D["Maj@k Sampling"]
    B --> E["RM@k Sampling"]
    
    C --> C1["Generate Single Solution\nwith temperature=0"]
    D --> D1["Generate k Solutions\nwith temperature=0.7"]
    E --> E1["Generate k Solutions\nwith temperature=0.7"]
    
    D1 --> D2["Group Similar Answers"]
    D2 --> D3["Select Most Common Answer"]
    
    E1 --> E2["Score Solutions\nwith Qwen2.5-Math-RM-72B"]
    E2 --> E3["Select Highest Scored Solution"]
    
    C1 --> F["Final Answer"]
    D3 --> F
    E3 --> F
    
    style A stroke-width:2px
    style F stroke-width:2px
```

Sources: [README.md:110-111](), [README.md:113-149]()

## Sampling Parameters

The framework uses specific sampling parameters for different models:

| Model | Method | Temperature | Top-p |
|-------|--------|-------------|-------|
| Qwen2.5-Math-Instruct | Maj@8, RM@8 | 0.7 | 0.8 |
| Qwen2-Math-Instruct | Maj@8, RM@8 | 1.0 | 0.9 |
| All models | Greedy | 0.0 | 1.0 |

For more complex problems like AIME 2024 and AMC 2023, the framework also supports higher sampling values like RM@64 and RM@256 to improve performance.

Sources: [README.md:110-111](), [README.md:194-205]()

## Benchmarks

The evaluation framework supports a diverse set of benchmarks in both English and Chinese:

### English Benchmarks:
- **GSM8K**: Grade school math word problems
- **MATH**: Challenging competition mathematics problems
- **MMLU-STEM**: Multiple-choice questions in STEM subjects
- **OlympiadBench**: Olympic-level math competition problems
- **CollegeMath**: College-level mathematics problems
- **AIME2024**: American Invitational Mathematics Examination
- **AMC2023**: American Mathematics Competition

### Chinese Benchmarks:
- **CMATH**: Chinese mathematical problems
- **GaoKao Math**: Chinese College Entrance Examination
- **CN Middle School 24**: China High School Entrance Examination

Sources: [README.md:161-167](), [README.md:173-175]()

## Evaluation Setup

### Requirements

Before running evaluations, specific dependencies must be installed:

```bash
cd latex2sympy
pip install -e .
cd ..
pip install -r requirements.txt 
pip install vllm==0.5.1 --no-build-isolation
pip install transformers==4.42.3
```

Note that adhering to the specified versions is crucial for reproducing the reported scores.

Sources: [README.md:212-226](), [evaluation/README.md:1-10]()

## Running Evaluations

The evaluation framework provides shell scripts for running evaluations with different models:

```mermaid
flowchart TD
    A["Evaluation Script\neval.sh"] --> B["Parameters"]
    
    B --> B1["PROMPT_TYPE"]
    B --> B2["MODEL_NAME_OR_PATH"]
    
    B1 -->|"For Qwen2.5-Math"| C1["qwen25-math-cot"]
    B1 -->|"For Qwen2-Math"| C2["qwen-boxed"]
    
    B2 --> D["Model Configuration"]
    
    D --> D1["Small Models\n(1.5B, 7B)"]
    D --> D2["Large Models\n(72B)"]
    
    D1 --> E1["Single GPU\nCUDA_VISIBLE_DEVICES=0"]
    D2 --> E2["Multiple GPUs\nCUDA_VISIBLE_DEVICES=0,1,2,3"]
    
    E1 --> F["Run Evaluation"]
    E2 --> F
    
    style A stroke-width:2px
    style F stroke-width:2px
```

Example command for evaluating Qwen2.5-Math-7B-Instruct:

```bash
PROMPT_TYPE="qwen25-math-cot"
export CUDA_VISIBLE_DEVICES="0"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-7B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH
```

For larger models like Qwen2.5-Math-72B-Instruct, multiple GPUs are required:

```bash
PROMPT_TYPE="qwen25-math-cot"
export CUDA_VISIBLE_DEVICES="0,1,2,3"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-72B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH
```

Sources: [README.md:227-248](), [evaluation/README.md:12-49]()

## Performance Metrics

The evaluation framework reports performance across various settings:

1. **Reasoning Approaches**:
   - Chain-of-Thought (CoT): Step-by-step reasoning
   - Tool-integrated Reasoning (TIR): Using Python interpreter

2. **Evaluation Settings**:
   - Greedy: Single deterministic solution
   - Maj@8: Majority voting from 8 samples
   - RM@8: Reward model ranking from 8 samples
   - Higher sampling (RM@64, RM@256) for complex problems

The metrics are reported separately for each benchmark, showing the percentage of correctly solved problems.

Sources: [README.md:176-177](), [README.md:194-205]()

## Acknowledgements

The evaluation framework is adapted from [math-evaluation-harness](https://github.com/ZubinGou/math-evaluation-harness).

Sources: [evaluation/README.md:51-52]()

---

