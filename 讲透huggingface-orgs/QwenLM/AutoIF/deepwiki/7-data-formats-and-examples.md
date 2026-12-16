<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/AutoIF · page 7 Data Formats and Examples · fetched 2026-11-18 -->

# Data Formats and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_data/augment_instructions.txt](sample_data/augment_instructions.txt)
- [sample_data/back_trans.jsonl](sample_data/back_trans.jsonl)
- [sample_data/eval_func_rft.jsonl](sample_data/eval_func_rft.jsonl)
- [sample_data/seed_instruction.txt](sample_data/seed_instruction.txt)

</details>



This document provides comprehensive documentation of all data formats used throughout the AutoIF pipeline, including input formats, intermediate processing formats, and final output formats for training. This covers the structural schemas, field definitions, and practical examples of data as it flows through the instruction augmentation, query processing, and DPO construction pipelines.

For information about the processing logic that transforms these data formats, see [Instruction Augmentation Pipeline](#3), [Query Processing Pipeline](#4), and [DPO Data Construction](#5). For training configuration details, see [Training Integration](#6).

## Data Flow Architecture

The AutoIF system processes data through multiple transformation stages, each with specific format requirements:

```mermaid
flowchart TD
    subgraph "Input Formats"
        A[seed_instruction.txt]
        B[augment_instructions.txt] 
        C[ShareGPT Dataset]
    end
    
    subgraph "Intermediate JSONL Formats"
        D[eval_func_rft.jsonl]
        E[cross_validation.jsonl]
        F[back_trans.jsonl]
        G[query_score_filter.jsonl]
    end
    
    subgraph "Output Training Formats"
        H[IF_sft_data.json]
        I[dpo_pairs.jsonl]
    end
    
    A --> |"RFT Processing"| B
    B --> |"Verification Generation"| D
    D --> |"Cross-Validation"| E
    E --> |"Back-Translation"| F
    C --> |"Query Processing"| G
    F --> |"SFT Construction"| H
    G --> |"DPO Construction"| I
    
    style A fill:#e1f5fe
    style B fill:#e1f5fe
    style C fill:#e1f5fe
    style H fill:#c8e6c9
    style I fill:#c8e6c9
```

Sources: [sample_data/seed_instruction.txt:1-36](), [sample_data/augment_instructions.txt:1-10](), [sample_data/eval_func_rft.jsonl:1-6](), [sample_data/back_trans.jsonl:1-6]()

## Text Input Formats

### Seed Instructions Format

The initial seed instructions are stored in plain text format with one instruction per line:

| Field | Type | Description |
|-------|------|-------------|
| Line Content | String | Single instruction constraint or formatting requirement |

**Example Structure:**
```
Answer with words that begin with the letter 'B'
Construct the reply as if it's a telegram STOP
Use only palindromes
```

**Schema Characteristics:**
- Encoding: UTF-8 text
- Line separator: `\n`
- No metadata headers
- Total count: 36 instructions

Sources: [sample_data/seed_instruction.txt:1-36]()

### Augmented Instructions Format

Post-RFT processing instructions maintain the same simple text format:

```
Answer with words that begin with the letter 'B'
Construct the reply as if it's a telegram STOP
Use only palindromes
Incorporate a famous movie quote seamlessly into your answer
```

Sources: [sample_data/augment_instructions.txt:1-10]()

## JSONL Intermediate Formats

### Evaluation Function RFT Format

The `eval_func_rft.jsonl` format contains generated evaluation functions and test cases:

```mermaid
graph TB
    subgraph "eval_func_rft.jsonl Structure"
        A["prompt"] --> A1["String: Generation prompt"]
        B["instruction"] --> B1["String: Original instruction"]
        C["gpt-answer"] --> C1["Array: Multiple JSON responses"]
        C1 --> D["func"]
        C1 --> E["cases"]
        D --> D1["String: Python evaluation function"]
        E --> E1["Array: Test case objects"]
        E1 --> F["input"]
        E1 --> G["output"]
        F --> F1["String: Test input"]
        G --> G1["Boolean: Expected result"]
    end
    
    style A fill:#fff3e0
    style B fill:#fff3e0
    style C fill:#fff3e0
```

**Field Definitions:**

| Field | Type | Description |
|-------|------|-------------|
| `prompt` | String | System prompt used to generate evaluation function |
| `instruction` | String | Original instruction being evaluated |
| `gpt-answer` | Array[String] | Multiple JSON responses containing evaluation functions |

**Nested JSON Structure in `gpt-answer`:**
| Field | Type | Description |
|-------|------|-------------|
| `func` | String | Python function code with `\n` line separators |
| `cases` | Array[Object] | Test cases for validation |
| `cases[].input` | String | Input text to test |
| `cases[].output` | Boolean/String | Expected evaluation result |

Sources: [sample_data/eval_func_rft.jsonl:1-6]()

### Back-Translation Format

The `back_trans.jsonl` format contains validation and consistency data:

```mermaid
graph TD
    subgraph "back_trans.jsonl Schema"
        A["instruction"] --> A1["String: Original instruction"]
        B["eval_func"] --> B1["Array: Function-score pairs"]
        B1 --> B2["[function_code, confidence_score]"]
        C["cases"] --> C1["Array: Test case pairs"]
        C1 --> C2["[test_input, expected_boolean]"]
        D["back_instruction"] --> D1["Array: Back-translated instructions"]
    end
    
    style A fill:#fce4ec
    style B fill:#fce4ec
    style C fill:#fce4ec
    style D fill:#fce4ec
```

**Field Schema:**

| Field | Type | Description |
|-------|------|-------------|
| `instruction` | String | Original instruction text |
| `eval_func` | Array[Array] | Evaluation functions with confidence scores |
| `eval_func[][0]` | String | Python function definition |
| `eval_func[][1]` | Float | Confidence score (0.0-1.0) |
| `cases` | Array[Array] | Test cases with expected outcomes |
| `cases[][0]` | String | Test input string |
| `cases[][1]` | Boolean | Expected evaluation result |
| `back_instruction` | Array[String] | Back-translated instruction variants |

**Example Entry:**
```json
{
  "instruction": "Use no words containing the letter 'E'",
  "eval_func": [
    ["def evaluate(response):\n    return 'e' not in response.lower()", 1.0],
    ["def evaluate(response):\n    words = response.split()\n    for word in words:\n        if 'e' in word.lower():\n            return False\n    return True", 1.0]
  ],
  "cases": [
    ["My lip", true],
    ["Every cloud has a silver lining", false]
  ],
  "back_instruction": [
    "Answer without using any words that contain the letter 'E'.",
    "Answer with words that do not contain the letter 'E'."
  ]
}
```

Sources: [sample_data/back_trans.jsonl:1-6]()

## Data Transformation Patterns

### Function Code Encoding

Python evaluation functions are stored as JSON strings with specific encoding rules:

| Original | Encoded | Usage |
|----------|---------|-------|
| `\n` | `\\n` | Line breaks in function code |
| `"` | `\"` | String literals within functions |
| `'` | `\'` | Character literals (optional) |

### Test Case Patterns

Test cases follow consistent boolean evaluation patterns:

```mermaid
graph LR
    subgraph "Test Case Evaluation Flow"
        A["Input String"] --> B["eval_func(input)"]
        B --> C["Boolean Result"]
        C --> D["Compare with Expected"]
        D --> E["Pass/Fail"]
    end
    
    style A fill:#e1f5fe
    style E fill:#c8e6c9
```

**Common Test Case Types:**
- **Positive Cases**: Input that should satisfy the instruction
- **Negative Cases**: Input that violates the instruction  
- **Edge Cases**: Boundary conditions (empty strings, special characters)

### Consistency Scoring

Evaluation functions include confidence scores indicating generation quality:

| Score Range | Interpretation |
|-------------|----------------|
| 1.0 | High confidence, validated function |
| 0.9 | Good quality with minor issues |
| < 0.9 | Lower confidence, may need review |

Sources: [sample_data/back_trans.jsonl:1-6](), [sample_data/eval_func_rft.jsonl:1-6]()

## Format Validation Requirements

### JSONL Compliance

All intermediate formats must maintain valid JSONL structure:
- One JSON object per line
- Valid JSON syntax for each line
- UTF-8 encoding
- No trailing commas
- Consistent field naming

### Function Code Validation

Python evaluation functions must follow specific patterns:
- Function name: `evaluate`
- Single parameter: `response`
- Return type: `boolean`
- No external dependencies beyond standard library
- Safe evaluation (no `eval()` calls on user input)

Sources: [sample_data/eval_func_rft.jsonl:1-6](), [sample_data/back_trans.jsonl:1-6]()

---

