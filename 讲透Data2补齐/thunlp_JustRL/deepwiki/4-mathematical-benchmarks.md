<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/JustRL · page 4 Mathematical Benchmarks · fetched 2026-11-22 -->

# Mathematical Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/AIME24/test.parquet](data/AIME24/test.parquet)
- [data/MATH-500/test.parquet](data/MATH-500/test.parquet)

</details>



This document provides a comprehensive overview of the nine mathematical reasoning benchmarks used to evaluate JustRL models. These datasets span competition mathematics, standard evaluation benchmarks, and specialized problem collections, providing diverse coverage of mathematical reasoning capabilities from high school to olympiad difficulty levels.

For information about how these benchmarks are processed during evaluation, see [Generation Phase](#3.1) and [Grading Phase](#3.2). For details on the Parquet schema implementation, see [Dataset Schema and Format](#4.3). For benchmark-specific details, see [Competition Benchmarks](#4.1) and [Standard Benchmarks](#4.2).

## Purpose and Selection Criteria

The nine benchmarks were selected to provide:

1. **Diverse difficulty levels**: From AMC (high school) to AIME (olympiad qualification) to recent competition problems (BRUMO25, CMIMC25, HMMT25)
2. **Multiple mathematical domains**: Algebra, Geometry, Number Theory, Combinatorics, Calculus
3. **Recent and challenging problems**: AIME24, AIME25, and 2025 competition problems provide up-to-date evaluation
4. **Standard community benchmarks**: MATH-500, Minerva, and Olympiad-Bench enable comparison with other research
5. **Format diversity**: Problems include pure symbolic mathematics, geometric diagrams (Asymptote code), and word problems

## Benchmark Overview

```mermaid
graph TB
    subgraph "data/"
        subgraph "Competition Math Benchmarks"
            AIME24["AIME24/<br/>test.parquet<br/>30 problems"]
            AIME25["AIME25/<br/>test.parquet<br/>30 problems"]
            AMC23["AMC23/<br/>test.parquet<br/>25 problems"]
            BRUMO25["BRUMO25/<br/>test.parquet<br/>85 problems"]
            CMIMC25["CMIMC25/<br/>test.parquet<br/>128 problems"]
            HMMT25["HMMT25/<br/>test.parquet<br/>96 problems"]
        end
        
        subgraph "Standard Benchmarks"
            MATH500["MATH-500/<br/>test.parquet<br/>500 problems"]
            MINERVA["Minerva/<br/>test.parquet<br/>272 problems"]
            OLYMPIAD["Olympiad-Bench/<br/>test.parquet<br/>431 problems"]
        end
    end
    
    subgraph "Evaluation Pipeline"
        GEN["gen_vllm.py<br/>Loads from data/*/test.parquet"]
        GRADE["grade.py<br/>Processes JSONL outputs"]
    end
    
    AIME24 --> GEN
    AIME25 --> GEN
    AMC23 --> GEN
    BRUMO25 --> GEN
    CMIMC25 --> GEN
    HMMT25 --> GEN
    MATH500 --> GEN
    MINERVA --> GEN
    OLYMPIAD --> GEN
    
    GEN --> GRADE
```

**Sources:** [README.md:49-74](), Diagram 1 from high-level architecture

## Benchmark Characteristics

| Benchmark | Category | Problems | N (generations) | Difficulty | Primary Domains |
|-----------|----------|----------|-----------------|------------|-----------------|
| AIME24 | Competition | 30 | 32 | Olympiad Qualification | Algebra, Geometry, Number Theory |
| AIME25 | Competition | 30 | 32 | Olympiad Qualification | Algebra, Geometry, Number Theory |
| AMC23 | Competition | 25 | 32 | High School | All domains |
| BRUMO25 | Competition | 85 | 32 | University Competition | Advanced topics |
| CMIMC25 | Competition | 128 | 32 | University Competition | All domains |
| HMMT25 | Competition | 96 | 32 | University Competition | All domains |
| MATH-500 | Standard | 500 | 4 | High School to College | Algebra, Geometry, Precalculus |
| Minerva | Standard | 272 | 4 | STEM Problems | Physics, Math, Engineering |
| Olympiad-Bench | Standard | 431 | 4 | Olympiad | Advanced Mathematics |

**Table Notes:**
- **N (generations)**: Number of solution attempts per problem during evaluation
- Competition benchmarks use N=32 for statistical confidence and best-of-N evaluation
- Standard benchmarks use N=4 for computational efficiency

**Sources:** [README.md:127-146](), [evals/gen_vllm.py]()

## Directory Structure and File Organization

All benchmarks follow a consistent directory structure within the `data/` folder:

```mermaid
graph LR
    ROOT["data/"]
    
    ROOT --> AIME24["AIME24/"]
    ROOT --> AIME25["AIME25/"]
    ROOT --> AMC23["AMC23/"]
    ROOT --> MATH500["MATH-500/"]
    ROOT --> MINERVA["Minerva/"]
    ROOT --> OLYMPIAD["Olympiad-Bench/"]
    ROOT --> BRUMO25["BRUMO25/"]
    ROOT --> CMIMC25["CMIMC25/"]
    ROOT --> HMMT25["HMMT25/"]
    
    AIME24 --> P1["test.parquet"]
    AIME25 --> P2["test.parquet"]
    AMC23 --> P3["test.parquet"]
    MATH500 --> P4["test.parquet"]
    MINERVA --> P5["test.parquet"]
    OLYMPIAD --> P6["test.parquet"]
    BRUMO25 --> P7["test.parquet"]
    CMIMC25 --> P8["test.parquet"]
    HMMT25 --> P9["test.parquet"]
```

Each benchmark directory contains exactly one `test.parquet` file that stores all problems in the standardized schema described in [Dataset Schema and Format](#4.3).

**Sources:** [README.md:49-74](), Diagram 4 from high-level architecture

## Unified Parquet Schema

All nine benchmarks adhere to a unified Parquet schema to enable consistent processing across datasets:

```mermaid
graph TB
    PARQUET["test.parquet"]
    
    PARQUET --> PROMPT["prompt: List<Struct>"]
    PARQUET --> SOURCE["data_source: String"]
    PARQUET --> ABILITY["ability: String"]
    PARQUET --> REWARD["reward_model: Struct"]
    PARQUET --> EXTRA["extra_info: Struct"]
    
    PROMPT --> CONTENT["content: String<br/>(LaTeX problem text)"]
    PROMPT --> ROLE["role: String<br/>(always 'user')"]
    
    REWARD --> TRUTH["ground_truth: String<br/>(expected answer)"]
    REWARD --> STYLE["style: String<br/>(usually 'rule')"]
    
    EXTRA --> INDEX["index: String<br/>(e.g., 'AIME24-0')"]
    EXTRA --> SPLIT["split: String<br/>(always 'test')"]
    
    SOURCE --> EXAMPLES["'AIME24', 'AIME25',<br/>'AMC23', 'MATH-500',<br/>etc."]
    ABILITY --> DOMAIN["'math'<br/>(all benchmarks)"]
```

**Schema Field Descriptions:**

- **`prompt`**: List of structured messages containing the problem statement
  - `content`: Full problem text with LaTeX notation and optional Asymptote graphics code
  - `role`: Message role (always `"user"` for these benchmarks)
  
- **`data_source`**: Identifier for the benchmark dataset (e.g., `"AIME24"`, `"MATH-500"`)

- **`ability`**: Domain classification (always `"math"` for mathematical reasoning)

- **`reward_model`**: Verification information
  - `ground_truth`: Expected answer in LaTeX `\boxed{}` format
  - `style`: Verification style hint (typically `"rule"` for rule-based verification)

- **`extra_info`**: Metadata for problem tracking
  - `index`: Unique problem identifier within the dataset (e.g., `"AIME24-0"` through `"AIME24-29"`)
  - `split`: Dataset split (always `"test"` for evaluation)

**Sources:** [data/AIME24/test.parquet](), Diagram 4 from high-level architecture

## Problem Content Characteristics

### LaTeX Mathematical Notation

All problems use LaTeX for mathematical expressions:

```
$\log_x\left(y^x\right) = \log_{x^{4y}}(10y)$
```

```
$\frac{m}{n}$ where $m$ and $n$ are relatively prime positive integers
```

Problems request answers in specific formats, typically using `\boxed{}` commands to denote the final answer.

### Asymptote Graphics Code

Geometric problems include Asymptote code for diagram generation:

```
[asy]
unitsize(0.3 inch);
draw(ellipse((0,0), 3, 1.75));
draw((-1.2,0.1)..(-0.8,-0.03)..(-0.4,-0.11)..(0,-0.15));
[/asy]
```

The evaluation system does not render these diagrams but includes them in the prompt text for model comprehension.

### Problem Structure Example

From [data/AIME24/test.parquet]():

```
Problem: Every morning Aya goes for a $9$-kilometer-long walk and 
stops at a coffee shop afterwards. When she walks at a constant 
speed of $s$ kilometers per hour, the walk takes her 4 hours, 
including $t$ minutes spent in the coffee shop...

Ground Truth: \boxed{204}
Index: AIME24-0
```

**Sources:** [data/AIME24/test.parquet:1-58](), Diagram 4 from high-level architecture

## Integration with Evaluation Pipeline

The benchmarks integrate with the evaluation system through standardized interfaces:

```mermaid
graph LR
    subgraph "Data Loading (gen_vllm.py)"
        LOAD["load_dataset()<br/>line ~50-60"]
        PARQUET["data/{benchmark}/test.parquet"]
    end
    
    subgraph "Problem Processing"
        EXTRACT["Extract prompt.content"]
        TEMPLATE["Apply PROMPT_TEMPLATE"]
        STORE["Store ground_truth"]
    end
    
    subgraph "Output (JSONL)"
        JSONL["example_id: extra_info.index<br/>ground_truth: reward_model.ground_truth<br/>output: model response"]
    end
    
    PARQUET --> LOAD
    LOAD --> EXTRACT
    EXTRACT --> TEMPLATE
    EXTRACT --> STORE
    TEMPLATE --> JSONL
    STORE --> JSONL
```

**Key Integration Points:**

1. **[evals/gen_vllm.py]()**: Loads `test.parquet` files and extracts `prompt[0].content` for generation
2. **`extra_info.index`**: Maps to `example_id` in output JSONL for problem tracking
3. **`reward_model.ground_truth`**: Stored in output JSONL for verification by [evals/grade.py]()
4. **`data_source`**: Used to organize outputs by benchmark in `justrl_eval_outputs/`

**Sources:** [evals/gen_vllm.py](), [evals/grade.py](), Diagram 2 from high-level architecture

## Benchmark Loading and Processing

The `gen_vllm.py` script loads benchmarks using the following pattern:

```mermaid
graph TB
    CONFIG["TASKS configuration<br/>in gen_vllm.py"]
    
    CONFIG --> T1["'aime24': 32 generations"]
    CONFIG --> T2["'aime25': 32 generations"]
    CONFIG --> T3["'amc23': 32 generations"]
    CONFIG --> T4["'math-500': 4 generations"]
    CONFIG --> T5["'minerva': 4 generations"]
    CONFIG --> T6["'olympiad': 4 generations"]
    CONFIG --> T7["'brumo25': 32 generations"]
    CONFIG --> T8["'cmimc25': 32 generations"]
    CONFIG --> T9["'hmmt25': 32 generations"]
    
    T1 --> WORKER["worker_process()<br/>Loads data/{task}/test.parquet"]
    T2 --> WORKER
    T3 --> WORKER
    T4 --> WORKER
    T5 --> WORKER
    T6 --> WORKER
    T7 --> WORKER
    T8 --> WORKER
    T9 --> WORKER
    
    WORKER --> OUTPUT["justrl_eval_outputs/{model}/<br/>{task}_t0.7_p0.9_n{N}-MNT31744.jsonl"]
```

Each benchmark is processed independently, with the generation count (N) determining the number of solution attempts per problem. Competition benchmarks use higher N values to enable robust best-of-N evaluation.

**Sources:** [evals/gen_vllm.py](), [README.md:49-74](), Diagram 5 from high-level architecture

## Performance Results by Benchmark

The evaluation results demonstrate model performance across the diverse benchmark set:

### JustRL-DeepSeek-1.5B Results

| Benchmark | Performance (@N) | Base Model Performance |
|-----------|------------------|------------------------|
| AIME24 | 52.60% (@32) | 29.90% |
| AIME25 | 38.75% (@32) | 22.40% |
| AMC23 | 91.02% (@32) | 63.82% |
| MATH-500 | 91.65% (@4) | 84.90% |
| Minerva | 51.47% (@4) | 34.65% |
| Olympiad-Bench | 67.99% (@4) | 45.95% |
| HMMT25 | 21.98% (@32) | 13.44% |
| BRUMO25 | 52.71% (@32) | 30.94% |
| CMIMC25 | 25.63% (@32) | 12.89% |

### JustRL-Nemotron-1.5B Results

| Benchmark | Performance (@N) | Base Model Performance |
|-----------|------------------|------------------------|
| AIME24 | 69.69% (@32) | 58.75% |
| AIME25 | 62.92% (@32) | 48.44% |
| AMC23 | 96.02% (@32) | 90.55% |
| MATH-500 | 94.15% (@4) | 92.40% |
| Minerva | 30.24% (@4) | 26.93% |
| Olympiad-Bench | 76.59% (@4) | 71.70% |
| HMMT25 | 40.63% (@32) | 30.10% |
| BRUMO25 | 66.88% (@32) | 61.67% |
| CMIMC25 | 41.72% (@32) | 30.08% |

**Key Observations:**

- Competition benchmarks (AIME, recent 2025 contests) show significant improvements
- Standard benchmarks (MATH-500) approach saturation near 92-94%
- Olympiad-Bench demonstrates strong performance gains from RL training
- Higher N values enable better best-of-N performance on challenging problems

**Sources:** [README.md:127-146]()

## Benchmark-Specific Considerations

### AIME (2024, 2025)

- **Problem Count**: 30 problems each
- **Format**: American Invitational Mathematics Examination
- **Answer Range**: Integer answers from 0 to 999
- **Difficulty**: Olympiad qualification level
- **Evaluation**: N=32 generations for statistical robustness

### AMC23

- **Problem Count**: 25 problems
- **Format**: American Mathematics Competition
- **Answer Range**: Multiple choice problems with definitive answers
- **Difficulty**: High school level with some challenging problems
- **Evaluation**: N=32 generations

### Recent Competition Problems (BRUMO25, CMIMC25, HMMT25)

- **Total Problems**: 309 across three competitions
- **Recency**: 2025 competition problems (most recent available)
- **Difficulty**: University-level mathematics competitions
- **Coverage**: BRUMO (85), CMIMC (128), HMMT (96)

### MATH-500

- **Problem Count**: 500 problems sampled from the MATH dataset
- **Domains**: Algebra, Geometry, Precalculus, Number Theory, etc.
- **Difficulty**: High school to early college level
- **Evaluation**: N=4 generations (efficiency focus)

### Minerva

- **Problem Count**: 272 STEM problems
- **Source**: Google's Minerva benchmark
- **Coverage**: Physics, mathematics, engineering problems
- **Format**: Mix of symbolic and numerical answers

### Olympiad-Bench

- **Problem Count**: 431 problems
- **Source**: International and national mathematics olympiads
- **Difficulty**: Competition-level mathematics
- **Domains**: All major mathematical areas

**Sources:** [README.md:127-146](), Diagram 1 from high-level architecture

---

