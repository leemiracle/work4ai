<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongWriter · page 4 AgentWrite Pipeline · fetched 2026-11-19 -->

# AgentWrite Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agentwrite/plan.py](agentwrite/plan.py)
- [agentwrite/write.py](agentwrite/write.py)

</details>



The AgentWrite Pipeline is an automated data construction system designed to generate high-quality, long-form content used to train LongWriter models. This pipeline creates the LongWriter-6k dataset by implementing a two-stage approach (planning followed by writing) that leverages GPT-4o to produce coherent, well-structured text up to 10,000+ words in length.

For information about training LongWriter models with the generated data, see [Training Pipeline](#3).

## Pipeline Overview

AgentWrite processes raw writing instructions to produce comprehensive long-form content through a sequential two-stage architecture:

```mermaid
flowchart TD
    Instructions["Writing Instructions"] --> Planning["Planning Stage (plan.py)"]
    Planning --> Plan["Content Plans"]
    Plan --> Writing["Writing Stage (write.py)"]
    Writing --> Content["Complete Long-form Content"]
    Content --> Dataset["LongWriter-6k Dataset"]
```

The pipeline operates in the following sequence:

1. **Input**: Raw writing instructions (e.g., "Write a 10000-word China travel guide")
2. **Planning Stage**: Generate a detailed paragraph-by-paragraph outline
3. **Writing Stage**: Expand each outline point into full paragraphs
4. **Output**: Produce a complete, coherent long-form document

Sources: [agentwrite/plan.py](), [agentwrite/write.py]()

## Component Interaction

The interaction between components follows this sequence diagram:

```mermaid
sequenceDiagram
    participant User
    participant Plan as "plan.py"
    participant Write as "write.py"
    participant GPT4 as "GPT-4o API"
    
    User->>Plan: Provide writing instruction
    Plan->>GPT4: Send instruction with plan template
    GPT4->>Plan: Return paragraph-by-paragraph plan
    Plan->>Write: Pass instruction and plan
    
    loop For each paragraph in plan
        Write->>GPT4: Send instruction, plan, current text, and current step
        GPT4->>Write: Generate next paragraph
        Write->>Write: Update current text with new paragraph
    end
    
    Write->>User: Return complete long-form content
```

This approach ensures content coherence through the careful planning stage and incremental paragraph generation that maintains context throughout the document.

Sources: [agentwrite/plan.py](), [agentwrite/write.py]()

## Data Flow

The AgentWrite Pipeline processes data through several JSONL files:

```mermaid
flowchart LR
    A["instructions.jsonl"] --> B["plan.py"]
    B --> C["plan.jsonl"]
    C --> D["write.py"]
    D --> E["write_cache.jsonl"]
    D --> F["write.jsonl (Final Output)"]
```

- **instructions.jsonl**: Contains the input writing prompts
- **plan.jsonl**: Stores the generated paragraph outlines
- **write_cache.jsonl**: Caches generated paragraphs to avoid redundant API calls
- **write.jsonl**: The final output containing complete documents

Sources: [agentwrite/plan.py:80-81](), [agentwrite/write.py:102-104]()

## Planning Stage

### Implementation

The planning stage is implemented in `plan.py` and converts raw writing instructions into structured paragraph-by-paragraph outlines:

```mermaid
flowchart LR
    subgraph "Planning Process"
        A["Load instructions.jsonl"] --> B["Apply template from prompts/plan.txt"]
        B --> C["Call GPT-4o API"]
        C --> D["Save outline to plan.jsonl"]
    end
```

Key implementation details:

| Component | Description |
|-----------|-------------|
| Input format | `{"prompt": "Write a 10000-word guide..."}`|
| Output format | `{"prompt": "...", "plan": "1. Introduction to China\n2. Geography overview\n..."}`|
| Template | Uses `prompts/plan.txt` as a system prompt template |
| Parallelization | Implements multiprocessing with configurable `world_size` |
| Error handling | Includes retry logic for API failures |

The planning stage runs as a standalone process and can be executed independently of the writing stage.

Sources: [agentwrite/plan.py:56-66](), [agentwrite/plan.py:78-105]()

## Writing Stage

### Implementation

The writing stage is implemented in `write.py` and transforms the paragraph outlines into complete content:

```mermaid
sequenceDiagram
    participant Plan as "plan.jsonl"
    participant Write as "write.py"
    participant Cache as "write_cache.jsonl"
    participant GPT4 as "GPT-4o API"
    participant Output as "write.jsonl"
    
    Write->>Plan: Load instruction and plan
    Write->>Cache: Check for cached paragraphs
    
    loop For each paragraph in plan
        alt Paragraph in cache
            Cache->>Write: Retrieve cached paragraph
        else Paragraph not in cache
            Write->>GPT4: Send context with current progress
            GPT4->>Write: Return generated paragraph
            Write->>Cache: Save to cache
        end
        Write->>Write: Append to document
    end
    
    Write->>Output: Save complete document
```

Key implementation details:

| Component | Description |
|-----------|-------------|
| Input format | `{"prompt": "...", "plan": "..."}`|
| Output format | `{"prompt": "...", "plan": "...", "write": ["paragraph1", "paragraph2", ...]}` |
| Template | Uses `prompts/write.txt` as system prompt template |
| Context window | Maintains running context by including previously generated text |
| Caching | Implements paragraph-level caching to avoid redundant API calls |
| Parallelization | Uses multiprocessing for handling multiple documents concurrently |

The writing stage implements an incremental generation approach where each new paragraph has access to all previously generated content, ensuring coherence throughout the document.

Sources: [agentwrite/write.py:56-88](), [agentwrite/write.py:99-137]()

## Using the AgentWrite Pipeline

### Prerequisites

- OpenAI API key with access to GPT-4o model
- Python environment with required libraries (requests, torch)

### Basic Usage

1. **Prepare input file**:
   Create an `instructions.jsonl` file with writing prompts:
   ```json
   {"prompt": "Write a 10000-word China travel guide"}
   {"prompt": "Write a 5000-word history of artificial intelligence"}
   ```

2. **Configure API key**:
   Set your OpenAI API key in both Python scripts:
   ```python
   GPT4_API_KEY = 'your-api-key-here'
   ```

3. **Run planning stage**:
   ```bash
   python plan.py
   ```

4. **Run writing stage**:
   ```bash
   python write.py
   ```

5. **Access final output**:
   The complete generated content will be available in `write.jsonl`

Sources: [agentwrite/plan.py:16-17](), [agentwrite/write.py:16-17]()

## Advanced Features

### Caching Mechanism

The writing stage implements an efficient caching system that:

1. Stores generated paragraphs in `write_cache.jsonl`
2. Reuses previously generated content for identical prompts
3. Reduces API costs and improves generation speed
4. Maintains cache across multiple runs

This feature is particularly useful when rerunning the pipeline with similar instructions or when API calls fail and need to be retried.

Sources: [agentwrite/write.py:112-119](), [agentwrite/write.py:78-79]()

### Parallel Processing

Both stages utilize multiprocessing to improve throughput:

```python
# Divides data into subsets for parallel processing
data_subsets = [data[i::world_size] for i in range(world_size)]
processes = []
for rank in range(world_size):
    p = mp.Process(target=get_pred, args=(...))
    p.start()
    processes.append(p)
```

This allows the pipeline to handle multiple instructions concurrently, significantly reducing total processing time.

Sources: [agentwrite/plan.py:98-105](), [agentwrite/write.py:130-137]()

## Integration with LongWriter Training

The output from AgentWrite serves as the primary training dataset for LongWriter models:

```mermaid
flowchart LR
    A["AgentWrite Pipeline"] --> B["LongWriter-6k Dataset"]
    B --> C["pre_tokenize_*.py"]
    C --> D["Training Pipeline"]
    D --> E["LongWriter Models"]
```

The dataset can be downloaded from the Hugging Face repository (THUDM/LongWriter-6k) and used for training your own models or combined with other data for fine-tuning existing models.

Sources: [README.md:62-67]()

## Conclusion

The AgentWrite Pipeline is a critical component of the LongWriter system, enabling the automatic generation of high-quality, long-form content for model training. Its two-stage approach ensures content with coherent structure and logical flow, while its implementation features like caching and parallel processing ensure efficient operation.

For more information about training models with this dataset, see [Training Pipeline](#3), and for evaluation of models trained on this data, see [Evaluation](#6).

---

