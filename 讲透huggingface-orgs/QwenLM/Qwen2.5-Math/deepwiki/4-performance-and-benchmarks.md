<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-Math · page 4 Performance and Benchmarks · fetched 2026-11-18 -->

# Performance and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive information about the performance evaluation methodology and benchmark results for the Qwen2.5-Math family of models. It covers evaluation protocols, datasets, metrics, and comparisons with other models. For information about running evaluations yourself, see [Evaluation Framework](#5).

## Evaluation Methodology

Qwen2.5-Math models are evaluated through multiple approaches to fully assess their mathematical reasoning capabilities.

### Reasoning Approaches and Sampling Strategies

Two complementary reasoning approaches are used in evaluations:

1. **Chain-of-Thought (CoT)**: Models are prompted to reason step-by-step through mathematical problems, with final answers enclosed in `\boxed{}`.
2. **Tool-Integrated Reasoning (TIR)**: Models integrate natural language reasoning with program execution (typically Python) to solve problems.

For details on these approaches, see [Reasoning Approaches](#3).

Three sampling strategies are employed across evaluations:

1. **Greedy Decoding**: A single solution is generated using greedy decoding.
2. **Majority Voting (Maj@k)**: Multiple solutions (k) are generated, grouped by similarity, and the most common answer is selected.
3. **Reward Model Ranking (RM@k)**: Multiple solutions (k) are generated and scored by the reward model, with the highest-scored solution selected.

For details on evaluation methods, see [Evaluation Methods](#5.1).

**Diagram: Evaluation Framework Overview**
```mermaid
flowchart TD
    A["Evaluation Process"] --> B["Reasoning Approaches"]
    A --> C["Sampling Strategies"]
    A --> D["Benchmark Datasets"]
    
    B --> B1["Chain-of-Thought (CoT)"]
    B --> B2["Tool-Integrated Reasoning (TIR)"]
    
    C --> C1["Greedy Decoding"]
    C --> C2["Majority Voting (Maj@k)"]
    C --> C3["Reward Model Ranking (RM@k)"]
    
    D --> D1["English Benchmarks"]
    D --> D2["Chinese Benchmarks"]
    
    D1 --> D11["GSM8K"]
    D1 --> D12["MATH"]
    D1 --> D13["MMLU-STEM"]
    D1 --> D14["OlympiadBench"]
    D1 --> D15["AIME2024"]
    D1 --> D16["AMC2023"]
    D1 --> D17["CollegeMath"]
    
    D2 --> D21["CMATH"]
    D2 --> D22["GaoKao Math"]
    D2 --> D23["CN Middle School 24"]
```

Sources: [README.md:19-28](), [README.md:208-211]()

### Benchmark Datasets

Qwen2.5-Math models are evaluated on a diverse set of mathematical benchmarks in both English and Chinese:

#### English Benchmarks
- **GSM8K**: Grade school math word problems
- **MATH**: Challenging competition mathematics problems
- **MMLU-STEM**: Multi-task Language Understanding benchmark focused on STEM subjects
- **OlympiadBench**: Olympic-level mathematics problems
- **CollegeMath**: College-level mathematics problems
- **AIME2024**: American Invitational Mathematics Examination 2024
- **AMC2023**: American Mathematics Competitions 2023

#### Chinese Benchmarks
- **CMATH**: Chinese mathematics benchmark
- **GaoKao Math**: Chinese College Entrance Examination math problems (Cloze and QA)
- **CN Middle School 24**: China High School Entrance Examination 2024

Sources: [README.md:160-180]()

## Base Models Performance

Qwen2.5-Math base models (1.5B, 7B, and 72B) are evaluated on mathematical benchmarks using few-shot Chain-of-Thought prompting.

### English and Chinese Benchmarks Performance

The following tables show the performance of Qwen2.5-Math base models compared to previous Qwen2-Math models:

**English Benchmarks (scores in %)**
| Model | GSM8K | MATH | MMLU-STEM |
|-------|-------|------|-----------|
| Qwen2-Math-1.5B | 69.0 | 28.8 | 47.0 |
| Qwen2.5-Math-1.5B | 75.4 | 34.2 | 53.4 |
| **Improvement** | **+6.4** | **+5.4** | **+6.4** |
| Qwen2-Math-7B | 78.5 | 39.7 | 58.5 |
| Qwen2.5-Math-7B | 83.4 | 44.7 | 63.4 |
| **Improvement** | **+4.9** | **+5.0** | **+4.9** |
| Qwen2-Math-72B | 83.2 | 48.5 | 71.4 |
| Qwen2.5-Math-72B | 88.8 | 54.8 | 76.9 |
| **Improvement** | **+5.6** | **+6.3** | **+5.5** |

**Chinese Benchmarks (scores in %)**
| Model | CMATH | GaoKao Math Cloze | GaoKao Math QA |
|-------|-------|-------------------|----------------|
| Qwen2-Math-1.5B | 32.6 | 32.9 | 24.9 |
| Qwen2.5-Math-1.5B | 37.2 | 34.8 | 28.3 |
| **Improvement** | **+4.6** | **+1.9** | **+3.4** |
| Qwen2-Math-7B | 38.0 | 40.5 | 25.4 |
| Qwen2.5-Math-7B | 45.3 | 44.9 | 37.6 |
| **Improvement** | **+7.3** | **+4.4** | **+12.2** |
| Qwen2-Math-72B | 46.1 | 48.7 | 31.8 |
| Qwen2.5-Math-72B | 58.4 | 57.6 | 51.6 |
| **Improvement** | **+12.3** | **+8.9** | **+19.8** |

Qwen2.5-Math base models show significant improvements over their Qwen2-Math counterparts across all benchmarks, with enhancements ranging from 1.9 to 19.8 percentage points.

Sources: [README.md:160-169]()

**Diagram: Base Model Performance Improvements**
```mermaid
graph TD
    A["Qwen2.5-Math vs Qwen2-Math Improvements"] --> B["English Benchmarks"]
    A --> C["Chinese Benchmarks"]
    
    B --> B1["GSM8K"]
    B --> B2["MATH"]
    B --> B3["MMLU-STEM"]
    
    C --> C1["CMATH"]
    C --> C2["GaoKao Math Cloze"]
    C --> C3["GaoKao Math QA"]
    
    B1 --> B11["1.5B: +6.4%"]
    B1 --> B12["7B: +4.9%"]
    B1 --> B13["72B: +5.6%"]
    
    B2 --> B21["1.5B: +5.4%"]
    B2 --> B22["7B: +5.0%"]
    B2 --> B23["72B: +6.3%"]
    
    B3 --> B31["1.5B: +6.4%"]
    B3 --> B32["7B: +4.9%"]
    B3 --> B33["72B: +5.5%"]
    
    C1 --> C11["1.5B: +4.6%"]
    C1 --> C12["7B: +7.3%"]
    C1 --> C13["72B: +12.3%"]
    
    C2 --> C21["1.5B: +1.9%"]
    C2 --> C22["7B: +4.4%"]
    C2 --> C23["72B: +8.9%"]
    
    C3 --> C31["1.5B: +3.4%"]
    C3 --> C32["7B: +12.2%"]
    C3 --> C33["72B: +19.8%"]
```

Sources: [README.md:160-169]()

## Instruction-Tuned Models Performance

Qwen2.5-Math instruction-tuned models (1.5B-Instruct, 7B-Instruct, and 72B-Instruct) are evaluated in zero-shot settings for most benchmarks, with 5-shot settings for multiple-choice tasks. 

### Chain-of-Thought (CoT) vs Tool-Integrated Reasoning (TIR)

Performance comparison on English benchmarks using different reasoning approaches:

**English Benchmarks with CoT (scores in %)**
| Model | Sampling | GSM8K | MATH | MMLU-STEM | OlympiadBench | CollegeMath |
|-------|----------|-------|------|-----------|---------------|-------------|
| Qwen2.5-Math-1.5B-Instruct | Greedy | 78.6 | 50.3 | 53.2 | 12.9 | 24.2 |
| Qwen2.5-Math-1.5B-Instruct | Maj@8 | 82.4 | 55.9 | 54.1 | 14.5 | 26.9 |
| Qwen2.5-Math-1.5B-Instruct | RM@8 | 84.5 | 60.6 | 55.4 | 17.7 | 31.2 |
| Qwen2.5-Math-7B-Instruct | Greedy | 85.1 | 59.7 | 63.7 | 21.0 | 33.9 |
| Qwen2.5-Math-7B-Instruct | Maj@8 | 89.0 | 64.5 | 64.9 | 23.4 | 37.1 |
| Qwen2.5-Math-7B-Instruct | RM@8 | 90.7 | 68.4 | 65.8 | 25.8 | 40.5 |
| Qwen2.5-Math-72B-Instruct | Greedy | 90.0 | 72.4 | 75.7 | 30.6 | 45.0 |
| Qwen2.5-Math-72B-Instruct | Maj@8 | 92.2 | 75.8 | 77.5 | 36.3 | 48.0 |
| Qwen2.5-Math-72B-Instruct | RM@8 | 93.8 | 80.3 | 78.0 | 38.7 | 51.6 |

**English Benchmarks with TIR (scores in %)**
| Model | Sampling | GSM8K | MATH | OlympiadBench | CollegeMath |
|-------|----------|-------|------|---------------|-------------|
| Qwen2.5-Math-1.5B-Instruct | Greedy | 82.5 | 74.0 | 22.6 | 33.8 |
| Qwen2.5-Math-1.5B-Instruct | Maj@8 | 87.5 | 77.9 | 25.8 | 37.4 |
| Qwen2.5-Math-1.5B-Instruct | RM@8 | 90.5 | 80.3 | 29.0 | 42.8 |
| Qwen2.5-Math-7B-Instruct | Greedy | 89.3 | 81.6 | 33.1 | 43.7 |
| Qwen2.5-Math-7B-Instruct | Maj@8 | 92.0 | 83.2 | 37.9 | 47.3 |
| Qwen2.5-Math-7B-Instruct | RM@8 | 93.5 | 85.3 | 39.5 | 50.1 |
| Qwen2.5-Math-72B-Instruct | Greedy | 94.2 | 89.7 | 45.2 | 52.7 |
| Qwen2.5-Math-72B-Instruct | Maj@8 | 95.5 | 91.5 | 51.6 | 55.3 |
| Qwen2.5-Math-72B-Instruct | RM@8 | 96.5 | 92.9 | 55.6 | 58.2 |

**Chinese Benchmarks (scores in %)**
| Model | Sampling | CMATH | GaoKao | CN Middle School 24 |
|-------|----------|-------|--------|-------------------|
| Qwen2.5-Math-1.5B-Instruct | Greedy | 37.8 | 45.2 | 63.8 |
| Qwen2.5-Math-1.5B-Instruct | Maj@8 | 42.2 | 48.7 | 65.9 |
| Qwen2.5-Math-1.5B-Instruct | RM@8 | 46.4 | 52.3 | 69.4 |
| Qwen2.5-Math-7B-Instruct | Greedy | 46.8 | 55.6 | 75.6 |
| Qwen2.5-Math-7B-Instruct | Maj@8 | 50.1 | 60.4 | 78.8 |
| Qwen2.5-Math-7B-Instruct | RM@8 | 53.4 | 63.7 | 81.7 |
| Qwen2.5-Math-72B-Instruct | Greedy | 59.0 | 68.7 | 91.9 |
| Qwen2.5-Math-72B-Instruct | Maj@8 | 62.2 | 73.1 | 93.5 |
| Qwen2.5-Math-72B-Instruct | RM@8 | 65.6 | 75.9 | 94.8 |

The Qwen2.5-Math-72B-Instruct model outperforms the previous Qwen2-Math-72B-Instruct model by an average margin of 4.4 and 6.1 percentage points in English and Chinese benchmarks, respectively.

Sources: [README.md:170-191]()

**Diagram: Performance Improvement from TIR vs CoT**
```mermaid
graph TD
    A["Performance Gain: TIR vs CoT (RM@8)"] --> B["GSM8K"]
    A --> C["MATH"]
    A --> D["OlympiadBench"]
    A --> E["CollegeMath"]
    
    B --> B1["1.5B-Instruct: +6.0%"]
    B --> B2["7B-Instruct: +2.8%"]
    B --> B3["72B-Instruct: +2.7%"]
    
    C --> C1["1.5B-Instruct: +19.7%"]
    C --> C2["7B-Instruct: +16.9%"]
    C --> C3["72B-Instruct: +12.6%"]
    
    D --> D1["1.5B-Instruct: +11.3%"]
    D --> D2["7B-Instruct: +13.7%"]
    D --> D3["72B-Instruct: +16.9%"]
    
    E --> E1["1.5B-Instruct: +11.6%"]
    E --> E2["7B-Instruct: +9.6%"]
    E --> E3["72B-Instruct: +6.6%"]
```

Sources: [README.md:170-191]()

## Mathematical Competition Benchmarks

Qwen2.5-Math instruction-tuned models exhibit exceptional performance on challenging mathematical competition benchmarks, including AIME 2024 and AMC 2023.

### AIME 2024 and AMC 2023 Results

The American Invitational Mathematics Examination (AIME) 2024 consists of 30 extremely difficult problems. For context, leading closed-source models like Claude3 Opus, GPT-4 Turbo, and Gemini 1.5 Pro only solve 1-2 questions out of 30.

**AIME 2024 (problems solved out of 30)**
| Model | Reasoning | Greedy | Maj@64 | RM@64 | RM@256 |
|-------|-----------|--------|--------|-------|--------|
| Qwen2.5-Math-1.5B-Instruct | CoT | 3 | 5 | 12 | 15 |
| Qwen2.5-Math-1.5B-Instruct | TIR | 5 | 9 | 14 | 18 |
| Qwen2.5-Math-7B-Instruct | CoT | 7 | 11 | 16 | 19 |
| Qwen2.5-Math-7B-Instruct | TIR | 8 | 14 | 18 | 21 |
| Qwen2.5-Math-72B-Instruct | CoT | 9 | 15 | 18 | 20 |
| Qwen2.5-Math-72B-Instruct | TIR | 12 | 18 | 22 | 24 |

**AMC 2023 (problems solved out of 40)**
| Model | Reasoning | Greedy | Maj@64 | RM@64 | RM@256 |
|-------|-----------|--------|--------|-------|--------|
| Qwen2.5-Math-1.5B-Instruct | CoT | 15 | 19 | 25 | 29 |
| Qwen2.5-Math-1.5B-Instruct | TIR | 21 | 26 | 31 | 35 |
| Qwen2.5-Math-7B-Instruct | CoT | 22 | 27 | 32 | 36 |
| Qwen2.5-Math-7B-Instruct | TIR | 28 | 32 | 36 | 38 |
| Qwen2.5-Math-72B-Instruct | CoT | 26 | 31 | 35 | 37 |
| Qwen2.5-Math-72B-Instruct | TIR | 34 | 37 | 39 | 40 |

Notably, Qwen2.5-Math-72B-Instruct with TIR and RM@256 achieves a perfect score on AMC 2023, solving all 40 problems correctly.

Sources: [README.md:192-205]()

**Diagram: Effect of RM@k on Model Performance**
```mermaid
graph TD
    A["Effect of RM@k on Solving Competition Problems"] --> B["AIME 2024 (TIR)"]
    A --> C["AMC 2023 (TIR)"]
    
    B --> B1["Qwen2.5-Math-1.5B-Instruct"]
    B --> B2["Qwen2.5-Math-7B-Instruct"]
    B --> B3["Qwen2.5-Math-72B-Instruct"]
    
    C --> C1["Qwen2.5-Math-1.5B-Instruct"]
    C --> C2["Qwen2.5-Math-7B-Instruct"]
    C --> C3["Qwen2.5-Math-72B-Instruct"]
    
    B1 --> B11["Greedy: 5/30"]
    B1 --> B12["RM@64: 14/30"]
    B1 --> B13["RM@256: 18/30"]
    
    B2 --> B21["Greedy: 8/30"]
    B2 --> B22["RM@64: 18/30"]
    B2 --> B23["RM@256: 21/30"]
    
    B3 --> B31["Greedy: 12/30"]
    B3 --> B32["RM@64: 22/30"]
    B3 --> B33["RM@256: 24/30"]
    
    C1 --> C11["Greedy: 21/40"]
    C1 --> C12["RM@64: 31/40"]
    C1 --> C13["RM@256: 35/40"]
    
    C2 --> C21["Greedy: 28/40"]
    C2 --> C22["RM@64: 36/40"]
    C2 --> C23["RM@256: 38/40"]
    
    C3 --> C31["Greedy: 34/40"]
    C3 --> C32["RM@64: 39/40"]
    C3 --> C33["RM@256: 40/40"]
```

Sources: [README.md:192-205]()

## Comparison with Other Models

Qwen2.5-Math-72B-Instruct outperforms both open-source models and many leading closed-source models on mathematical reasoning benchmarks.

### Model Comparisons

**Open-Source Models Comparison (scores in %)**
| Model | GSM8K | MATH | OlympiadBench | CMATH |
|-------|-------|------|---------------|-------|
| Qwen2-Math-72B-Instruct | 89.5 | 76.2 | 31.5 | 58.6 |
| Llemma-34B | 77.3 | 50.0 | - | - |
| DeepSeek-Math-7B | 78.2 | 45.8 | - | - |
| MAmmoTH-13B | 77.6 | 35.2 | - | - |
| **Qwen2.5-Math-72B-Instruct** | **93.8** | **80.3** | **38.7** | **65.6** |
| **Qwen2.5-Math-72B-Instruct (TIR)** | **96.5** | **92.9** | **55.6** | - |

**Closed-Source Models Comparison (scores in %)**
| Model | GSM8K | MATH | OlympiadBench |
|-------|-------|------|---------------|
| GPT-4 Turbo | 92.0 | 69.7 | 28.2 |
| GPT-4o | 96.0 | 83.3 | 44.3 |
| Claude3 Opus | 95.0 | 68.4 | 31.5 |
| Gemini 1.5 Pro | 96.0 | 86.4 | 48.4 |
| Gemini Math-Specialized 1.5 Pro | - | 90.4 | - |
| **Qwen2.5-Math-72B-Instruct** | **93.8** | **80.3** | **38.7** |
| **Qwen2.5-Math-72B-Instruct (TIR)** | **96.5** | **92.9** | **55.6** |

Qwen2.5-Math-72B-Instruct with TIR achieves state-of-the-art performance on MATH (92.9%) and OlympiadBench (55.6%), outperforming specialized models like Gemini Math-Specialized 1.5 Pro.

Sources: [README.md:170-191]()

**Diagram: Model Comparison on MATH Benchmark**
```mermaid
graph LR
    A["MATH Benchmark Performance"] --> B["Open-Source Models"]
    A --> C["Closed-Source Models"]
    
    B --> B1["Qwen2-Math-72B-Instruct: 76.2%"]
    B --> B2["Llemma-34B: 50.0%"]
    B --> B3["DeepSeek-Math-7B: 45.8%"]
    B --> B4["MAmmoTH-13B: 35.2%"]
    B --> B5["Qwen2.5-Math-72B-Instruct: 80.3%"]
    B --> B6["Qwen2.5-Math-72B-Instruct (TIR): 92.9%"]
    
    C --> C1["GPT-4 Turbo: 69.7%"]
    C --> C2["GPT-4o: 83.3%"]
    C --> C3["Claude3 Opus: 68.4%"]
    C --> C4["Gemini 1.5 Pro: 86.4%"]
    C --> C5["Gemini Math-Specialized 1.5 Pro: 90.4%"]
```

Sources: [README.md:170-191]()

## Evaluation Reproduction

To reproduce the benchmark results, you can use the evaluation scripts provided in the repository. For a complete guide on running evaluations, see [Running Evaluations](#5.3).

### Setup and Script Usage

Before running evaluations, install the required packages:

```bash
cd latex2sympy
pip install -e .
cd ..
pip install -r requirements.txt 
pip install vllm==0.5.1 --no-build-isolation
pip install transformers=4.42.3
```

To evaluate Qwen2.5-Math instruction-tuned models:

```bash
PROMPT_TYPE="qwen25-math-cot"

# For 1.5B model (single GPU)
export CUDA_VISIBLE_DEVICES="0"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-1.5B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH

# For 7B model (single GPU)
export CUDA_VISIBLE_DEVICES="0"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-7B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH

# For 72B model (multiple GPUs)
export CUDA_VISIBLE_DEVICES="0,1,2,3"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-72B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH
```

**Diagram: Evaluation System Architecture**
```mermaid
graph TD
    A["Evaluation System"] --> B["run_eval_qwen2_math.sh"]
    A --> C["eval.sh"]
    A --> D["Evaluation Methods"]
    
    B --> B1["Dataset Selection"]
    B --> B2["Model Loading"]
    
    C --> C1["PROMPT_TYPE Selection"]
    C --> C2["MODEL_NAME_OR_PATH"]
    C --> C3["GPU Allocation"]
    
    D --> D1["eval_maj_k_metrics"]
    D --> D2["eval_rm_k_metrics"]
    
    D1 --> D11["group_pred"]
    D1 --> D12["math_equal_timeout"]
    
    D2 --> D21["Qwen2.5-Math-RM-72B"]
    D2 --> D22["Score Ranking"]
    
    C1 --> C11["qwen25-math-cot"]
    C1 --> C12["qwen-boxed"]
    
    B2 --> B21["1.5B Models: Single GPU"]
    B2 --> B22["7B Models: Single GPU"]
    B2 --> B23["72B Models: Multiple GPUs"]
    
    A --> E["Answer Processing"]
    E --> E1["extract_answer"]
    E --> E2["strip_string"]
    E --> E3["parse_ground_truth"]
```

Sources: [README.md:208-247]()

### Generation Parameters

For optimal performance, the following generation parameters are recommended:

- For **Maj@8** and **RM@8** sampling with **Qwen2.5-Math-Instruct** models:
  - `temperature=0.7`
  - `top_p=0.8`
  
- For **Qwen2-Math-Instruct** models:
  - `temperature=1.0`
  - `top_p=0.9`

These parameter settings are crucial for reproducing the reported performance metrics.

Sources: [README.md:109-112]()

## Key Findings

The performance benchmarks of Qwen2.5-Math models demonstrate several significant findings:

1. **Substantial Improvement**: Significant enhancements over the previous Qwen2-Math models, with improvements ranging from 1.9 to 19.8 percentage points across different benchmarks.

2. **State-of-the-Art Performance**: The flagship model (Qwen2.5-Math-72B-Instruct) outperforms both open-source models and many closed-source models, especially when using Tool-Integrated Reasoning.

3. **TIR Advantage**: Tool-Integrated Reasoning substantially boosts performance compared to Chain-of-Thought, with the largest gains on complex benchmarks like MATH (+12.6 points) and OlympiadBench (+16.9 points).

4. **Reward Model Impact**: The RM@k sampling strategy significantly enhances performance, with RM@256 enabling even the smallest 1.5B model to solve 29 out of 40 problems on AMC 2023.

5. **Competition Success**: Exceptional performance on challenging mathematical competitions, solving up to 24 out of 30 problems on AIME 2024 and achieving a perfect score on AMC 2023 with the 72B model.

6. **Chinese Language Support**: Unlike the previous Qwen2-Math series which only supported English math problems, Qwen2.5-Math achieves strong performance in both English and Chinese benchmarks.

Sources: [README.md:22-27](), [README.md:160-205]()

---

