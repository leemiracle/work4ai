<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongBench · page 5 Advanced Usage · fetched 2026-11-19 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pred.py](pred.py)

</details>



This page covers advanced evaluation features in LongBench v2 that go beyond standard model assessment. We focus on specialized evaluation techniques designed to test different aspects of long-context understanding and reasoning capabilities.

For information about basic setup and core components, see [Core Components](#4).

```mermaid
flowchart TD
    A["pred.py Command Line Options"] --> B["Standard Evaluation"]
    A --> C["Chain-of-Thought\n(--cot)"]
    A --> D["No-Context Evaluation\n(--no_context)"]
    A --> E["Retrieval-Augmented Generation\n(--rag N)"]
    
    B --> F["template_0shot.txt"]
    C --> G["template_0shot_cot.txt\ntemplate_0shot_cot_ans.txt"]
    D --> H["template_no_context.txt"]
    E --> I["template_rag.txt"]
    
    F --> J["Model Inference"]
    G --> J
    H --> J
    I --> J
    
    K["retrieve.py"] --> E
```

Sources: [pred.py:17-20](), [pred.py:154-156]()

## Evaluation Modes

LongBench v2 offers several specialized evaluation modes that can be enabled through command-line arguments to the `pred.py` script. Each mode tests different aspects of model capabilities.

| Evaluation Mode | Command Flag | Purpose |
|----------------|-------------|---------|
| Standard | (default) | Basic evaluation with full context |
| Chain-of-Thought | `--cot` | Tests reasoning capabilities |
| No-Context | `--no_context` | Tests knowledge without context |
| RAG | `--rag N` | Tests with retrieved context chunks |

Sources: [pred.py:152-158]()

## RAG Evaluation

The Retrieval-Augmented Generation (RAG) mode evaluates models with only the most relevant portions of the context rather than the entire document. This tests a model's ability to work with retrieval systems in a realistic setting.

### How It Works

1. Instead of passing the full context to the model, the system uses pre-retrieved context chunks
2. Only the top-N most relevant chunks are provided to the model
3. The model must answer questions based on these limited retrieved chunks

### Usage

To evaluate a model in RAG mode, use the `--rag` parameter followed by the number of chunks to retrieve:

```bash
python pred.py --model GLM-4-9B-Chat --rag 5
```

This retrieves the top 5 most relevant context chunks for each question.

```mermaid
sequenceDiagram
    participant Data as "Dataset"
    participant Retriever as "retrieve.py"
    participant Predictor as "pred.py"
    participant Model as "LLM Model"
    
    Data->>Predictor: Load dataset item
    Predictor->>Retriever: Request top-N chunks
    Retriever->>Predictor: Return retrieved chunks
    Predictor->>Model: Query with RAG template
    Model->>Predictor: Return prediction
    Predictor->>Predictor: Extract answer
    Predictor->>Predictor: Save results
```

Sources: [pred.py:82-86](), [pred.py:156]()

### Implementation Details

When RAG mode is enabled:

1. The system expects each dataset item to have a `retrieved_context` field containing pre-retrieved chunks
2. Retrieved chunks are sorted by their chunk index (`c_idx`)
3. The chunks are formatted and combined into a single context string
4. The RAG-specific prompt template (`prompts/0shot_rag.txt`) is used

The output file name will include the RAG parameter value (e.g., `GLM-4-9B-Chat_rag_5.jsonl`).

Sources: [pred.py:82-86](), [pred.py:119]()

## Chain-of-Thought Evaluation

Chain-of-Thought (CoT) evaluation assesses a model's reasoning capabilities by prompting it to generate a step-by-step thought process before providing a final answer.

### How It Works

1. The model is first prompted to generate reasoning using a CoT-specific template
2. The generated reasoning is captured as `response_cot`
3. A follow-up prompt is sent that includes both the original question and the reasoning
4. The model produces a final answer based on its reasoning

```mermaid
flowchart LR
    A["Dataset Item"] --> B["CoT Prompt"]
    B --> C["LLM"]
    C --> D["Reasoning Chain"]
    D --> E["Answer Extraction Prompt"]
    E --> F["LLM"]
    F --> G["Final Answer"]
    
    subgraph "First Pass"
        B
        C
        D
    end
    
    subgraph "Second Pass"
        E
        F
        G
    end
```

Sources: [pred.py:90](), [pred.py:100-106]()

### Usage

To evaluate a model using Chain-of-Thought prompting:

```bash
python pred.py --model GLM-4-9B-Chat --cot
```

### Implementation Details

When CoT mode is enabled:

1. The system uses the CoT-specific prompt template (`prompts/0shot_cot.txt`)
2. The model generates a longer response (max_new_tokens increased to 1024)
3. The reasoning is saved in the `response_cot` field of the result
4. A follow-up prompt (`prompts/0shot_cot_ans.txt`) is sent that incorporates the reasoning
5. The final answer is extracted from the second response

The output file name will include the CoT indicator (e.g., `GLM-4-9B-Chat_cot.jsonl`).

Sources: [pred.py:90](), [pred.py:95-106](), [pred.py:122]()

## No-Context Evaluation

No-Context evaluation tests a model's ability to answer questions without providing the long context document. This effectively measures a model's memorization of facts rather than its understanding of the provided context.

### How It Works

1. The context document is completely omitted from the prompt
2. Only the question and multiple-choice options are provided
3. The model must rely on its pre-trained knowledge to answer

```mermaid
flowchart TD
    A["Dataset Item"] --> B["Skip Context"]
    B --> C["No-Context Prompt"]
    C --> D["LLM"]
    D --> E["Model Response"]
    E --> F["Answer Extraction"]
    F --> G["A, B, C, or D"]
```

Sources: [pred.py:87-88](), [pred.py:155]()

### Usage

To evaluate a model without providing context:

```bash
python pred.py --model GLM-4-9B-Chat --no_context
```

### Implementation Details

When No-Context mode is enabled:

1. The system uses the no-context prompt template (`prompts/0shot_no_context.txt`)
2. The context field is ignored when formatting the prompt
3. The model is effectively evaluated on the same questions, but must rely on its parametric knowledge

The output file name will include the no-context indicator (e.g., `GLM-4-9B-Chat_no_context.jsonl`).

Sources: [pred.py:87-88](), [pred.py:120]()

## Combining Evaluation Modes

LongBench v2 does not currently support combining different evaluation modes (such as RAG with CoT). Each mode must be run separately.

```mermaid
flowchart TD
    A["Dataset"] --> B["Standard\nEvaluation"]
    A --> C["Chain-of-Thought\nEvaluation"]
    A --> D["No-Context\nEvaluation"]
    A --> E["RAG\nEvaluation"]
    
    B --> F["results/model.jsonl"]
    C --> G["results/model_cot.jsonl"]
    D --> H["results/model_no_context.jsonl"]
    E --> I["results/model_rag_N.jsonl"]
    
    F --> J["result.py"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Final Metrics"]
```

Sources: [pred.py:119-125](), [README.md:80-85]()

## Choosing the Right Evaluation Mode

Different evaluation modes highlight different model capabilities:

| Mode | When to Use | What It Measures |
|------|------------|-----------------|
| Standard | Default evaluation | Overall long-context understanding |
| Chain-of-Thought | Reasoning-focused tasks | Step-by-step reasoning capabilities |
| No-Context | Testing parametric knowledge | Model's factual recall without context |
| RAG | Realistic retrieval scenarios | Performance with retrieved chunks |

For comprehensive model assessment, it's recommended to run all evaluation modes and compare performance across them.

Sources: [README.md:80-85]()

## Advanced Processing Options

In addition to the evaluation modes, LongBench v2 provides additional processing options:

### Parallel Processing

By default, `pred.py` processes examples using multiple parallel processes. You can control the number of parallel processes with the `--n_proc` argument:

```bash
python pred.py --model GLM-4-9B-Chat --n_proc 8
```

This is particularly useful for large evaluations to speed up the process.

Sources: [pred.py:157](), [pred.py:141-148]()

### Custom Save Directory

You can specify a custom directory for saving results:

```bash
python pred.py --model GLM-4-9B-Chat --save_dir custom_results
```

Sources: [pred.py:152]()

## Technical Implementation Details

### Prompt Templates

All evaluation modes use different prompt templates located in the `prompts/` directory:

| Mode | Template File |
|------|--------------|
| Standard | `prompts/0shot.txt` |
| Chain-of-Thought | `prompts/0shot_cot.txt` and `prompts/0shot_cot_ans.txt` |
| No-Context | `prompts/0shot_no_context.txt` |
| RAG | `prompts/0shot_rag.txt` |

The prompts are loaded at runtime and populated with the appropriate content.

Sources: [pred.py:17-20]()

### Answer Extraction

All evaluation modes use the same answer extraction logic to determine the final multiple-choice selection (A, B, C, or D) from the model's response:

1. The system looks for patterns like "The correct answer is (A)" or "The correct answer is A"
2. If a valid answer is found, it's compared to the ground truth
3. The result is stored in the `judge` field (true/false)

Sources: [pred.py:58-68](), [pred.py:109-110]()

### Context Truncation

For very long contexts that exceed a model's maximum context length, LongBench v2 applies a truncation strategy:

1. Encode the prompt using the model's tokenizer
2. If the token count exceeds the model's maximum length:
   - Keep the first half of the tokens
   - Keep the last half of the tokens
   - Discard the middle portion

This ensures that both the beginning and end of the context are preserved.

Sources: [pred.py:24-35]()

---

