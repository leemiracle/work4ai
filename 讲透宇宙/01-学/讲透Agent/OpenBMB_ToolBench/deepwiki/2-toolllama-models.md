<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ToolBench · page 2 ToolLLaMA Models · fetched 2026-11-13 -->

# ToolLLaMA Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [toolbench/model/model_adapter.py](toolbench/model/model_adapter.py)
- [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv](toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv)

</details>



This document provides an overview of the ToolLLaMA models in the ToolBench framework. ToolLLaMA is a series of language models fine-tuned on ToolBench data to master the usage of thousands of real-world APIs. These models are designed to follow complex instructions that require tool use, execute API calls properly, and reason about the results to accomplish user tasks.

For information about training these models, see [Training Infrastructure](#4). For details on using these models in inference pipelines, see [Inference Pipeline](#5).

## Overview of ToolLLaMA

ToolLLaMA models are specialized large language models built on top of LLaMA architecture, fine-tuned to interact with tools through API calls. They are designed to:

1. Parse user requests that require using tools
2. Select appropriate APIs for completing tasks
3. Construct valid API calls with correct parameters
4. Interpret API responses
5. Chain multiple API calls together when needed
6. Generate coherent explanations and answers that incorporate API results

These models serve as the core reasoning engine within the ToolBench framework, bridging natural language understanding with programmatic tool execution.

```mermaid
flowchart TD
    classDef system fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    User(["User Query"]) --> Pipeline
    subgraph "ToolBench Framework"
        Pipeline["QA Pipeline"] --> ToolLLaMA["ToolLLaMA Model"]
        ToolLLaMA --> Reasoning["Reasoning & Planning"]
        Reasoning --> ToolExecution["Tool Execution"]
        ToolExecution --> APICall["API Calls"]
        APICall --> Response["API Response"]
        Response --> ToolLLaMA
        Retriever["API Retriever"] -.-> Pipeline
    end
    Pipeline --> Answer(["Final Answer"])
```

Sources: [README.md:27-86](README.md:27-86), [README_ZH.md:27-90](README_ZH.md:27-90)

## Model Variants

ToolBench provides several variants of ToolLLaMA models with different characteristics:

| Model Version | Base Model | Training Method | Data Version | Special Features |
|---------------|------------|----------------|--------------|-----------------|
| ToolLLaMA-2-7b-v2 | LLaMA-2-7b | Full Fine-tuning | Latest | Stronger tool capabilities, lower API hallucination |
| ToolLLaMA-7b-v1 | LLaMA-7b | Full Fine-tuning | 0801 | First stable version |
| ToolLLaMA-7b-LoRA-v1 | LLaMA-7b | LoRA Fine-tuning | 0801 | Parameter-efficient training |
| ToolLLaMA-Retriever | LLaMA-7b | LoRA Fine-tuning | 0801 | Integrated with API retriever for open-domain tool use |

The different variants allow for deployment flexibility based on computational resources and specific use cases. The LoRA versions require less compute for training and lower memory footprint, while the full fine-tuned versions typically achieve better performance.

```mermaid
graph TD
    classDef base fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef variant fill:#f9f9f9,stroke:#333,stroke-width:2px;
    
    LLaMA["LLaMA Base Models"] --> LLaMA7b["LLaMA-7b"]
    LLaMA --> LLaMA2["LLaMA-2-7b"]
    
    LLaMA7b --> ToolLLaMA7b["ToolLLaMA-7b-v1<br>Full Fine-tuning"]
    LLaMA7b --> ToolLLaMALoRA["ToolLLaMA-7b-LoRA-v1<br>LoRA Fine-tuning"]
    LLaMA7b --> ToolLLaMARetriever["ToolLLaMA-Retriever<br>With API Retriever"]
    
    LLaMA2 --> ToolLLaMA2["ToolLLaMA-2-7b-v2<br>Latest Data"]
    
    class LLaMA,LLaMA7b,LLaMA2 base;
    class ToolLLaMA7b,ToolLLaMALoRA,ToolLLaMARetriever,ToolLLaMA2 variant;
```

Sources: [README.md:148-150](README.md:148-150), [README_ZH.md:147-148](README_ZH.md:147-148)

## Model Architecture

ToolLLaMA models are built on the LLaMA architecture with specific modifications to enhance tool-use capabilities. They leverage the same transformer-based architecture as their base models but with extended context length to accommodate long reasoning chains and API responses.

### Architecture Details

- **Foundation**: Based on LLaMA/LLaMA-2 transformer architecture
- **Context Length**: Extended from 2048 to 8192 tokens to support complex tool interactions
- **Vocabulary**: Uses the same vocabulary as the original LLaMA models
- **Prompt Format**: Follows specialized templates for tool execution

The model adapters in the codebase provide different templates for interacting with ToolLLaMA models, with support for both multi-turn conversations and single-round interactions.

```mermaid
graph TD
    classDef main fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    User["User Query"] --> Preprocessing["Input Preprocessing"]
    Preprocessing --> Tokenizer["ToolLLaMA Tokenizer"]
    Tokenizer --> LLaMAModel["LLaMA Base Model<br>(Transformer Architecture)"]
    LLaMAModel --> ToolAdapter["Tool-specific Adapter Layers"]
    ToolAdapter --> Output["Output Generation"]
    Output --> Parser["Structured Output Parser"]
    Parser --> ToolCall["Tool Call Format"]
    
    class LLaMAModel,ToolAdapter main;
    class User,Preprocessing,Tokenizer,Output,Parser,ToolCall component;
```

Sources: [toolbench/model/model_adapter.py:248-283](toolbench/model/model_adapter.py:248-283)

### Integration with Tool Execution

ToolLLaMA models are designed to work seamlessly with different inference algorithms, particularly with the Depth-First Search Decision Tree (DFSDT) method, which enhances the planning and reasoning capabilities for complex tasks requiring multiple tool calls.

The models receive API documentation as part of their input context, which includes:
- Tool descriptions
- API endpoint details
- Required and optional parameters
- Method types (GET, POST, etc.)

Based on this information, the models generate structured outputs that conform to the expected API call formats, enabling direct execution by the runtime environment.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Pipeline as "QA Pipeline"
    participant ToolLLaMA as "ToolLLaMA Model"
    participant API as "API Service"
    
    User->>Pipeline: Submit Query
    Pipeline->>ToolLLaMA: Format Input with API Docs
    ToolLLaMA->>ToolLLaMA: Generate Reasoning
    ToolLLaMA->>Pipeline: Generate Tool Call
    Pipeline->>API: Execute API Call
    API->>Pipeline: Return API Response
    Pipeline->>ToolLLaMA: Format API Response
    ToolLLaMA->>ToolLLaMA: Generate Further Reasoning
    ToolLLaMA->>Pipeline: Final Answer
    Pipeline->>User: Return Result
```

Sources: [README.md:107-116](README.md:107-116), [README_ZH.md:109-116](README_ZH.md:109-116)

## Training Process

ToolLLaMA models are trained on the ToolBench dataset, which consists of tool-use examples across single-tool and multi-tool scenarios. The training process involves:

1. **Data Preparation**: Preprocessing annotated data from the ToolBench dataset
2. **Fine-tuning**: Either full fine-tuning or LoRA parameter-efficient fine-tuning
3. **Evaluation**: Testing on hold-out test sets from different tool scenarios

### Training Data

The training data includes a diverse range of interactions with over 16,000 APIs from various domains. Each training example includes:
- User instructions
- Model's reasoning process
- Tool execution steps
- Tool responses
- Final answers

The data is organized into three main groups:
- G1: Single-tool scenarios
- G2: Intra-category multi-tool scenarios
- G3: Intra-collection multi-tool scenarios

```mermaid
graph TD
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:2px;
    
    RawData["Raw API Documentation<br>16,464 APIs"] --> Instructions["Instruction Generation"]
    Instructions --> SingleTool["G1: Single Tool<br>Instructions"]
    Instructions --> IntraCat["G2: Intra-Category<br>Multi-Tool Instructions"]
    Instructions --> IntraColl["G3: Intra-Collection<br>Multi-Tool Instructions"]
    
    SingleTool --> DFSDT["DFSDT Annotation Process"]
    IntraCat --> DFSDT
    IntraColl --> DFSDT
    
    DFSDT --> Annotated["Annotated Solution Paths<br>126K Examples"]
    Annotated --> Preprocessor["Preprocessing for Training"]
    Preprocessor --> TrainingData["Final Training Dataset"]
    
    class RawData,Instructions,SingleTool,IntraCat,IntraColl,Annotated,TrainingData data;
    class DFSDT,Preprocessor process;
```

Sources: [README.md:94-145](README.md:94-145), [README_ZH.md:94-145](README_ZH.md:94-145)

### Full Fine-tuning vs. LoRA

ToolBench supports two training approaches for ToolLLaMA models:

1. **Full Fine-tuning**:
   - Updates all model parameters
   - Generally achieves better performance
   - Requires significant computational resources (2+ GPUs)
   - Uses FSDP (Fully Sharded Data Parallel) for efficient training

2. **LoRA Fine-tuning**:
   - Only updates a small set of adapter parameters
   - More memory-efficient
   - Faster training time
   - Can run on fewer/smaller GPUs
   - Uses DeepSpeed for optimization

Both approaches use similar hyperparameters including learning rate of 5e-5, cosine learning rate scheduler, and context length of 8192 tokens.

Sources: [README.md:208-276](README.md:208-276), [README_ZH.md:205-276](README_ZH.md:205-276)

## Performance

ToolLLaMA models demonstrate strong tool-use capabilities, with performance comparable to closed-source models like ChatGPT. The models are evaluated using the ToolEval framework on two key metrics:

1. **Pass Rate**: Percentage of tasks completed successfully
2. **Win Rate**: Preference comparison against ChatGPT-ReACT

### Pass Rate Results

| Model | Average | G1-Inst. | G1-Tool | G1-Cate. | G2-Inst. | G2-Cate. | G3-Inst. |
|-------|---------|----------|---------|----------|----------|----------|----------|
| ToolLLaMA-DFSDT | 66.7 | 57 | 61 | 62 | 77 | 77 | 66 |
| ToolLLaMA-Retriever | 67.3 | 64 | 64 | 60.5 | 81.5 | 68.5 | 65 |
| ChatGPT-DFSDT | 64.8 | 54.5 | 65 | 60.5 | 75 | 71.5 | 62 |
| ChatGPT-ReACT | 40.2 | 41.5 | 44 | 44.5 | 42.5 | 46.5 | 22 |

### Win Rate Results

| Model | Average | G1-Inst. | G1-Tool | G1-Cate. | G2-Inst. | G2-Cate. | G3-Inst. |
|-------|---------|----------|---------|----------|----------|----------|----------|
| ToolLLaMA-DFSDT | 60 | 55 | 55.3 | 54.5 | 68.5 | 58 | 69 |
| ToolLLaMA-Retriever | 63.1 | 62.3 | 59 | 55 | 68.5 | 60.8 | 73 |
| ChatGPT-DFSDT | 64.3 | 60.5 | 62 | 57.3 | 72 | 64.8 | 69 |

The data shows that ToolLLaMA models outperform ChatGPT when using the DFSDT method, particularly in multi-tool scenarios (G2, G3). The retriever-enhanced version performs especially well on single-tool instructions with the benefit of open-domain API retrieval.

Sources: [README.md:617-652](README.md:617-652), [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv](toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv)

## Use Cases and Integration

ToolLLaMA models are designed to serve various use cases within the ToolBench framework:

### Closed-Domain Tool Use

For scenarios where specific APIs are known in advance, ToolLLaMA can directly use these tools:

```bash
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model toolllama \
    --model_path ToolBench/ToolLLaMA-7b \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json
```

### Open-Domain Tool Use

For scenarios where the appropriate APIs need to be retrieved on-the-fly:

```bash
python toolbench/inference/qa_pipeline_open_domain.py \
    --tool_root_dir data/toolenv/tools/ \
    --corpus_tsv_path data/retrieval/G1/corpus.tsv \
    --retrieval_model_path /path/to/retrival_model \
    --retrieved_api_nums 5 \
    --backbone_model toolllama \
    --model_path huggyllama/llama-7b \
    --lora \
    --lora_path /path/to/toolllama_lora
```

### Web Service Interface

ToolLLaMA can be deployed as a web service for interactive use:

```bash
python toolbench/inference/toolbench_server.py \
    --tool_root_dir data/toolenv/tools/ \
    --corpus_tsv_path data/retrieval/G1/corpus.tsv \
    --retrieval_model_path /path/to/retrival_model \
    --backbone_model toolllama \
    --model_path huggyllama/llama-7b \
    --lora \
    --lora_path /path/to/toolllama_lora
```

These integrations make ToolLLaMA a versatile component in building tool-augmented AI systems.

```mermaid
graph TD
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef interface fill:#f9f9f9,stroke:#333,stroke-width:2px;
    
    ToolLLaMA["ToolLLaMA Models"] --> ClosedDomain["qa_pipeline.py<br>Closed-Domain"]
    ToolLLaMA --> OpenDomain["qa_pipeline_open_domain.py<br>Open-Domain"]
    ToolLLaMA --> WebService["toolbench_server.py<br>Web Interface"]
    
    ClosedDomain --> SingleTool["Single-Tool Scenarios"]
    ClosedDomain --> MultiTool["Multi-Tool Scenarios"]
    OpenDomain --> APIRetriever["API Retriever Integration"]
    WebService --> REST["REST API Endpoints"]
    REST --> UI["Web UI Client"]
    
    class ToolLLaMA,ClosedDomain,OpenDomain,WebService interface;
    class SingleTool,MultiTool,APIRetriever,REST,UI component;
```

Sources: [README.md:280-498](README.md:280-498), [README_ZH.md:280-498](README_ZH.md:280-498)

## Future Developments

The ToolBench team continues to improve ToolLLaMA models with the stated goal of reaching GPT-4's tool-use capability. Future developments include:

1. Expanding the training dataset with more diverse API interactions
2. Improving the stability and reliability of API execution
3. Reducing API hallucination (generating invalid API calls)
4. Enhancing open-domain API retrieval for broader tool coverage
5. Creating more efficient versions that require less computational resources

These ongoing developments aim to make ToolLLaMA more capable, reliable, and accessible for various applications requiring advanced tool-use capabilities.

Sources: [README.md:652-654](README.md:652-654), [README_ZH.md:654-656](README_ZH.md:654-656)

---

