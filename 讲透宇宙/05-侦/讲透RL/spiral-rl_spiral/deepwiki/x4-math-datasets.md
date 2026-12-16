<!-- source: DeepWiki mcp.deepwiki.com · repo spiral-rl/spiral · extra page Math Datasets · fetched 2026-12-07 -->

# Math Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/data/asdiv/test.jsonl](evals/benchmarks/math-evaluation-harness/data/asdiv/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/gaokao2024_mix/test.jsonl](evals/benchmarks/math-evaluation-harness/data/gaokao2024_mix/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/gaokao_math_cloze/test.jsonl](evals/benchmarks/math-evaluation-harness/data/gaokao_math_cloze/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/gaokao_math_qa/test.jsonl](evals/benchmarks/math-evaluation-harness/data/gaokao_math_qa/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl](evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/addsub.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/addsub.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/multiarith.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/multiarith.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/singleeq.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/singleeq.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/singleop.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/singleop.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/test.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mmlu_stem/test.jsonl](evals/benchmarks/math-evaluation-harness/data/mmlu_stem/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/sat_math/test.jsonl](evals/benchmarks/math-evaluation-harness/data/sat_math/test.jsonl)

</details>



This document covers the mathematical datasets used within the SPIRAL evaluation framework for assessing mathematical reasoning capabilities. These datasets span elementary arithmetic through advanced mathematical concepts and are primarily located in the math evaluation harness component.

For information about the evaluation pipeline that processes these datasets, see [Math Evaluation Pipeline](#3.1.4). For details about the LaTeX processing system used with some datasets, see [LaTeX Processing System](#3.1.1).

## Dataset Categories and Organization

The math datasets are organized into several categories based on difficulty level, problem type, and source:

```mermaid
graph TB
    subgraph "Elementary Mathematics"
        MAWPS["MAWPS<br/>Word Problems"]
        ASDiv["ASDiv<br/>Diverse Arithmetic"]
        GSM8K["GSM8K<br/>Grade School Math"]
    end
    
    subgraph "Advanced Mathematics"
        MMLU["MMLU STEM<br/>College Level"]
        MATH_DS["MATH Dataset<br/>Competition Problems"]
    end
    
    subgraph "International Assessments"
        GAOKAO_QA["Gaokao QA<br/>Multiple Choice"]
        GAOKAO_CLOZE["Gaokao Cloze<br/>Fill-in-Blank"]
        GAOKAO_MIX["Gaokao 2024<br/>Mixed Format"]
    end
    
    subgraph "Data Location"
        DATA_DIR["evals/benchmarks/math-evaluation-harness/data/"]
    end
    
    DATA_DIR --> MAWPS
    DATA_DIR --> ASDiv
    DATA_DIR --> GSM8K
    DATA_DIR --> MMLU
    DATA_DIR --> GAOKAO_QA
    DATA_DIR --> GAOKAO_CLOZE
    DATA_DIR --> GAOKAO_MIX
```

Sources: [evals/benchmarks/math-evaluation-harness/data/mawps/test.jsonl:1-10](), [evals/benchmarks/math-evaluation-harness/data/asdiv/test.jsonl:1-10](), [evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl:1-10]()

## Dataset Schemas and Formats

Different datasets use varying JSON schema formats to represent mathematical problems:

```mermaid
graph LR
    subgraph "Schema Types"
        WORD_PROB["Word Problem Schema<br/>{input, target}"]
        STEP_SOLVE["Step Solution Schema<br/>{question, answer}"]
        MULTI_CHOICE["Multiple Choice Schema<br/>{question, options, label}"]
        MIXED_FORMAT["Mixed Format Schema<br/>{question, answer, choice_answer}"]
    end
    
    subgraph "Datasets"
        MAWPS_DS["MAWPS Variants"]
        GSM8K_DS["GSM8K"]
        MMLU_DS["MMLU STEM"]
        GAOKAO_DS["Gaokao Datasets"]
    end
    
    WORD_PROB --> MAWPS_DS
    STEP_SOLVE --> GSM8K_DS
    MULTI_CHOICE --> MMLU_DS
    MIXED_FORMAT --> GAOKAO_DS
```

### MAWPS Dataset Family

The MAWPS (Math Word Problems) collection includes multiple sub-datasets with different problem complexities:

| Dataset File | Problem Type | Schema Fields | Example Count |
|--------------|--------------|---------------|---------------|
| `singleeq.jsonl` | Single equation | `input`, `target` | 508 |
| `addsub.jsonl` | Addition/subtraction | `input`, `target` | 395 |
| `multiarith.jsonl` | Multi-step arithmetic | `input`, `target` | 600 |
| `singleop.jsonl` | Single operation | `input`, `target` | 562 |

Sources: [evals/benchmarks/math-evaluation-harness/data/mawps/test.jsonl:1-50](), [evals/benchmarks/math-evaluation-harness/data/mawps/singleeq.jsonl:1-20]()

### GSM8K Dataset

GSM8K contains grade school math problems with detailed step-by-step solutions:

```json
{
  "question": "Janet's ducks lay 16 eggs per day...",
  "answer": "Janet sells 16 - 3 - 4 = <<16-3-4=9>>9 duck eggs a day.\nShe makes 9 * 2 = $<<9*2=18>>18 every day...",
  "idx": 0
}
```

The `answer` field contains both the reasoning steps and arithmetic calculations with verification markers (`<<calculation>>`).

Sources: [evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl:1-10]()

### International Assessment Datasets

The Gaokao datasets represent Chinese national college entrance exam problems:

```mermaid
graph TD
    subgraph "Gaokao Dataset Types"
        QA["gaokao_math_qa<br/>Multiple Choice"]
        CLOZE["gaokao_math_cloze<br/>Fill-in-Blank"]
        MIX2024["gaokao2024_mix<br/>Mixed Format"]
    end
    
    subgraph "Content Features"
        LATEX["LaTeX Mathematical<br/>Expressions"]
        CHINESE["Chinese Language<br/>Text"]
        IMAGES["Image References<br/>(Some Problems)"]
    end
    
    QA --> LATEX
    CLOZE --> LATEX
    MIX2024 --> LATEX
    QA --> CHINESE
    CLOZE --> CHINESE
    MIX2024 --> CHINESE
    MIX2024 --> IMAGES
```

Sources: [evals/benchmarks/math-evaluation-harness/data/gaokao_math_qa/test.jsonl:1-20](), [evals/benchmarks/math-evaluation-harness/data/gaokao_math_cloze/test.jsonl:1-10]()

## Dataset Integration Points

The datasets integrate with the evaluation system through standardized loading and processing:

```mermaid
graph LR
    subgraph "Data Files"
        JSONL_FILES["*.jsonl Files"]
    end
    
    subgraph "Processing Pipeline"
        LOADER["Dataset Loader"]
        PARSER["Answer Parser"]
        EXECUTOR["Code Executor"]
    end
    
    subgraph "Evaluation Components"
        HARNESS["Math Evaluation<br/>Harness"]
        GRADER["Answer Grading<br/>System"]
    end
    
    JSONL_FILES --> LOADER
    LOADER --> PARSER
    PARSER --> EXECUTOR
    EXECUTOR --> HARNESS
    HARNESS --> GRADER
```

### Answer Format Variations

Different datasets require different answer extraction and validation approaches:

| Dataset Type | Answer Format | Validation Method |
|--------------|---------------|-------------------|
| MAWPS | Numeric (`43.0`) | Direct comparison |
| GSM8K | Step-by-step with final number | Extract final number |
| MMLU | Multiple choice index | Index matching |
| Gaokao Cloze | LaTeX expressions | Symbolic comparison |

Sources: [evals/benchmarks/math-evaluation-harness/data/mawps/test.jsonl:1-5](), [evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl:1-5]()

## Problem Complexity Distribution

The datasets cover a wide range of mathematical complexity:

```mermaid
graph TB
    subgraph "Elementary Level"
        SINGLE_OP["Single Operations<br/>2 + 3 = ?"]
        WORD_BASIC["Basic Word Problems<br/>Simple arithmetic"]
    end
    
    subgraph "Intermediate Level"
        MULTI_STEP["Multi-step Problems<br/>GSM8K style"]
        ALGEBRA["Basic Algebra<br/>Equation solving"]
    end
    
    subgraph "Advanced Level"
        COMPETITION["Competition Math<br/>MATH dataset"]
        COLLEGE["College Level<br/>MMLU STEM"]
        GAOKAO_ADV["Advanced Gaokao<br/>Complex reasoning"]
    end
    
    SINGLE_OP --> MULTI_STEP
    WORD_BASIC --> MULTI_STEP
    MULTI_STEP --> COMPETITION
    ALGEBRA --> COLLEGE
    COMPETITION --> GAOKAO_ADV
    COLLEGE --> GAOKAO_ADV
```

Sources: [evals/benchmarks/math-evaluation-harness/data/mawps/singleop.jsonl:1-10](), [evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl:1-5](), [evals/benchmarks/math-evaluation-harness/data/mmlu_stem/test.jsonl:1-10]()

---

