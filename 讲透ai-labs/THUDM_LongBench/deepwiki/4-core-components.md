<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongBench · page 4 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pred.py](pred.py)

</details>



This page provides an overview of the main system components in LongBench v2 and explains how they interact with each other. It covers the high-level architecture, key components, configuration mechanisms, and data flow within the evaluation framework. For detailed information about specific components, see [Prediction System (pred.py)](#4.1), [Model Configuration](#4.2), and [vLLM Integration](#4.3).

## System Architecture Overview

LongBench v2 is designed as a modular evaluation framework for assessing long-context capabilities in large language models. The system consists of several interconnected components that work together to load datasets, serve models, run predictions, and process results.

```mermaid
flowchart TD
    A["Hugging Face Datasets"] -->|"load_dataset()"| B["LongBench v2 Dataset"]
    
    C["LLM Model"] -->|"Deploy with"| D["vLLM Server"]
    
    B --> E["pred.py"]
    D -->|"OpenAI-compatible API"| E
    
    E -->|"Optional"| F["retrieve.py"]
    F -->|"Retrieved contexts"| E
    
    E -->|"Generates predictions"| G["Model Predictions"]
    G --> H["result.py"]
    H -->|"Processes"| I["Evaluation Results"]
    
    J["Configuration Files"] -->|"Load model paths\nand context lengths"| E
    
    subgraph "Config Files"
        K["model2path.json"]
        L["model2maxlen.json"]
    end
    
    J --- K
    J --- L
```

**System Architecture: Main Components and Data Flow**

Sources: [README.md:30-90](), [pred.py:1-20]()

## Key Components

### Dataset Loading System

The dataset loading system retrieves the LongBench v2 benchmark data, which contains multiple-choice questions with long contexts ranging from 8k to 2M words across six task categories.

```python
from datasets import load_dataset
dataset = load_dataset('THUDM/LongBench-v2', split='train')
```

The dataset follows a standardized format with fields including question, choices (A-D), answer, context, and metadata (domain, difficulty, length).

Sources: [README.md:33-38](), [pred.py:127-128]()

### Model Serving System (vLLM)

LongBench v2 uses vLLM to deploy and serve language models with an OpenAI-compatible API interface. vLLM optimizes inference for large language models and allows setting parameters like tensor parallelism and context window size.

```mermaid
flowchart LR
    A["Model Path\n(e.g., THUDM/glm-4-9b-chat)"] --> B["vLLM Server"]
    B -->|"OpenAI-compatible API"| C["http://127.0.0.1:8000/v1"]
    
    subgraph "vLLM Parameters"
        D["--tensor-parallel-size"]
        E["--gpu-memory-utilization"]
        F["--max_model_len"]
    end
    
    D --> B
    E --> B
    F --> B
```

**Model Serving with vLLM**

Sources: [README.md:64-75](), [pred.py:75-79]()

### Prediction System (pred.py)

The prediction system (`pred.py`) is the core component that handles the entire evaluation process. It:
1. Loads the dataset and configuration
2. Constructs prompts based on evaluation mode
3. Queries the model through the vLLM server
4. Extracts answers and calculates accuracy

```mermaid
flowchart TD
    A["pred.py"] --> B{"Prompting Strategy"}
    
    B -->|"Standard"| C["template_0shot"]
    B -->|"Chain-of-Thought"| D["template_0shot_cot"]
    B -->|"No Context"| E["template_no_context"]
    B -->|"RAG"| F["template_rag"]
    
    C --> G["query_llm()"]
    D --> G
    E --> G
    F --> G
    
    G --> H["extract_answer()"]
    H --> I["Save Results"]
    
    J["Config Files"] --> K["model2path.json"]
    J --> L["model2maxlen.json"]
    
    K --> G
    L --> G
```

**Prediction System Components**

Sources: [pred.py:13-56](), [pred.py:70-114]()

### Result Processing System (result.py)

The result processing system analyzes the prediction outputs and calculates evaluation metrics. While not shown in the provided code snippets, this component is referenced in the README as the final step in the evaluation process.

Sources: [README.md:89]()

## Configuration System

LongBench v2 uses a configuration system based on JSON files to manage model paths and context limitations.

### Model Path Configuration

The `model2path.json` file maps user-friendly model names to their actual paths or identifiers. This allows users to refer to models by simple names while the system handles the mapping to appropriate model repositories or API endpoints.

```
{
    "GLM-4-9B-Chat": "THUDM/glm-4-9b-chat",
    "Llama-3.1-70B-Instruct": "meta-llama/Llama-3.1-70B-Instruct",
    // Other model mappings
}
```

Sources: [pred.py:12](), [pred.py:37-38]()

### Context Length Configuration

The `model2maxlen.json` file specifies the maximum context window length for each supported model. This is crucial for long-context evaluation as it determines how much of the provided context can be processed by the model.

```
{
    "GLM-4-9B-Chat": 131072,
    "Llama-3.1-70B-Instruct": 131072,
    // Other model length settings
}
```

When a prompt exceeds the maximum length, the system truncates it by keeping the first and last portions of the context:

```python
if len(input_ids) > max_len:
    input_ids = input_ids[:max_len//2] + input_ids[-max_len//2:]
    prompt = tokenizer.decode(input_ids, skip_special_tokens=True)
```

Sources: [pred.py:13](), [pred.py:24-35]()

## Evaluation Modes

LongBench v2 supports multiple evaluation modes to comprehensively assess model capabilities:

```mermaid
flowchart TD
    A["LongBench v2\nEvaluation Modes"] --> B["Standard Evaluation"]
    A --> C["Chain-of-Thought (CoT)"]
    A --> D["No-Context Evaluation"]
    A --> E["RAG Evaluation"]
    
    subgraph "Prompt Templates"
        F["template_0shot.txt"]
        G["template_0shot_cot.txt"]
        H["template_no_context.txt"]
        I["template_rag.txt"]
    end
    
    B --- F
    C --- G
    D --- H
    E --- I
    
    J["CLI Arguments"] --> K["--cot"]
    J --> L["--no_context"]
    J --> M["--rag N"]
    
    K -->|"Enables"| C
    L -->|"Enables"| D
    M -->|"Enables with\ntop-N contexts"| E
```

**Evaluation Modes and Their CLI Arguments**

Sources: [pred.py:16-20](), [pred.py:80-92](), [pred.py:151-157]()

### Standard Evaluation

In standard evaluation mode, the model is presented with the question, choices, and the full context. This tests the basic ability to comprehend and reason over long contexts.

Sources: [pred.py:20](), [pred.py:92]()

### Chain-of-Thought Evaluation

When using the `--cot` flag, the system prompts the model to generate intermediate reasoning steps before providing the final answer. This tests the model's ability to break down complex reasoning tasks over long contexts.

Sources: [pred.py:19](), [pred.py:91](), [pred.py:95-96](), [pred.py:100-106]()

### No-Context Evaluation

The `--no_context` flag enables evaluation without providing the long context, testing the model's memorization capabilities rather than its context processing abilities.

Sources: [pred.py:18](), [pred.py:88]()

### RAG Evaluation

When using the `--rag N` parameter, the system uses the top-N retrieved contexts from an external retrieval system, allowing evaluation of models augmented with retrieval capabilities.

Sources: [pred.py:17](), [pred.py:83-86]()

## Workflow Sequence

The following diagram illustrates the complete workflow sequence for evaluating a model in LongBench v2:

```mermaid
sequenceDiagram
    participant User
    participant Dataset as "Dataset Loader"
    participant vLLM as "vLLM Server"
    participant pred as "pred.py"
    participant result as "result.py"
    
    User->>vLLM: Deploy model (vllm serve)
    Note over vLLM: Model running at http://127.0.0.1:8000/v1
    
    User->>pred: Run inference (python pred.py --model MODEL)
    pred->>Dataset: Load LongBench v2 dataset
    Dataset-->>pred: Dataset loaded
    
    loop For each question in dataset
        alt RAG Enabled (--rag N)
            pred->>pred: Get top-N contexts from retrieved_context
        end
        
        pred->>pred: Prepare prompt based on evaluation mode
        pred->>vLLM: Send prompt to model API
        vLLM-->>pred: Return model response
        
        alt CoT Enabled (--cot)
            pred->>pred: Save reasoning as response_cot
            pred->>vLLM: Follow-up for final answer
            vLLM-->>pred: Return final answer
        end
        
        pred->>pred: Extract answer and judge correctness
        pred->>pred: Save results to output file
    end
    
    User->>result: Process results (python result.py)
    result-->>User: Final evaluation metrics
```

**Complete Workflow Sequence for LongBench v2 Evaluation**

Sources: [README.md:64-90](), [pred.py:70-114](), [pred.py:115-149]()

## Integration Points

The system provides several integration points for customization:

1. **Model Integration**: Add new models by updating the configuration files
   - Add model path mapping to `model2path.json`
   - Add context length to `model2maxlen.json`

2. **Evaluation Mode Extensions**: Create new prompt templates for additional evaluation strategies

3. **RAG Integration**: Connect custom retrieval systems by modifying the retrieved context handling

Sources: [pred.py:12-13](), [pred.py:17-20](), [pred.py:82-86]()

For detailed information about specific components, see [Prediction System (pred.py)](#4.1), [Model Configuration](#4.2), and [vLLM Integration](#4.3).

---

