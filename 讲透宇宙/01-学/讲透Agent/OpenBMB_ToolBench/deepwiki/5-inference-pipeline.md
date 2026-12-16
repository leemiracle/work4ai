<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ToolBench · page 5 Inference Pipeline · fetched 2026-11-13 -->

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/inference_chatgpt_pipeline.sh](scripts/inference_chatgpt_pipeline.sh)
- [scripts/inference_davinci_pipeline.sh](scripts/inference_davinci_pipeline.sh)
- [scripts/inference_toolllama_lora_pipeline.sh](scripts/inference_toolllama_lora_pipeline.sh)
- [scripts/inference_toolllama_lora_pipeline_open_domain.sh](scripts/inference_toolllama_lora_pipeline_open_domain.sh)
- [scripts/inference_toolllama_pipeline.sh](scripts/inference_toolllama_pipeline.sh)
- [toolbench/inference/Downstream_tasks/rapidapi.py](toolbench/inference/Downstream_tasks/rapidapi.py)
- [toolbench/inference/qa_pipeline.py](toolbench/inference/qa_pipeline.py)
- [toolbench/inference/server.py](toolbench/inference/server.py)

</details>



## Purpose and Scope

The Inference Pipeline is a core component of the ToolBench framework, responsible for executing language models with tool-use capabilities to solve real-world tasks. It provides the infrastructure for models to interact with external tools (primarily through RapidAPI) in both close-domain and open-domain settings. This page covers the architecture, components, and usage of the inference pipeline.

For information about the ToolLLaMA models themselves, see [ToolLLaMA Models](#2). For specific inference algorithms used in the pipeline, see [Inference Algorithms](#5.3).

## Pipeline Architecture

The Inference Pipeline implements a mechanism for language models to interact with external tools to solve tasks. It handles loading models, setting up environments with appropriate tools, executing reasoning algorithms, and processing results.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        direction TB
        Runner["pipeline_runner"]
        EnvWrapper["rapidapi_wrapper"]
        Algorithms["Reasoning Algorithms<br/>(DFS/CoT)"]
        LLM["Language Model<br/>(ToolLLaMA/ChatGPT/Davinci)"]
        
        Runner -->|"creates"| EnvWrapper
        Runner -->|"initializes"| LLM
        Runner -->|"executes"| Algorithms
        Algorithms -->|"calls"| LLM
        LLM -->|"generates actions"| EnvWrapper
        EnvWrapper -->|"executes tools"| ApiService["RapidAPI Service"]
        ApiService -->|"returns results"| EnvWrapper
        EnvWrapper -->|"provides observations"| Algorithms
    end
    
    InputQuery["User Query + Tool Descriptions"] -->|"input"| Runner
    Runner -->|"output"| FinalAnswer["Final Answer"]
```

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:391-552](), [toolbench/inference/qa_pipeline.py:1-34]()

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Runner as pipeline_runner
    participant Env as rapidapi_wrapper
    participant LLM as Language Model
    participant Algorithm as Reasoning Algorithm
    participant API as RapidAPI Service
    
    User->>Runner: Query + Tool Descriptions
    Runner->>Env: Create environment with tools
    Runner->>Algorithm: Execute reasoning algorithm
    
    loop Until final answer
        Algorithm->>LLM: Generate next step
        LLM->>Algorithm: Return action to take
        
        alt Tool Call
            Algorithm->>Env: Execute tool (action_name, action_input)
            Env->>API: Make API call
            API->>Env: Return API response
            Env->>Algorithm: Return observation
        else Finish
            Algorithm->>Runner: Return final answer
        end
    end
    
    Runner->>User: Final answer
```

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:483-529]()

## Key Components

### Pipeline Runner

The `pipeline_runner` class is the central controller of the inference pipeline. It manages the execution flow from input query to final answer.

Key responsibilities:
- Loading the appropriate language model
- Setting up the environment with tools
- Generating tasks from the input query file
- Running each task using the specified inference method

```mermaid
classDiagram
    class pipeline_runner {
        +args
        +add_retrieval
        +process_id
        +server
        +task_list
        +__init__(args, add_retrieval, process_id, server)
        +get_backbone_model()
        +get_retriever()
        +get_args()
        +generate_task_list()
        +method_converter()
        +run_single_task()
        +run()
    }
    
    class rapidapi_wrapper {
        +tool_root_dir
        +toolbench_key
        +rapidapi_key
        +functions
        +max_observation_length
        +step(action_name, action_input)
    }
    
    pipeline_runner --> rapidapi_wrapper : creates
```

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:391-552]()

### Environment Wrapper (rapidapi_wrapper)

The `rapidapi_wrapper` class serves as the environment for the model to interact with tools. It extends the `base_env` class and provides the interface between the reasoning algorithms and external APIs.

Key functionalities:
- Processing tool descriptions into a format usable by the model
- Converting API JSON to OpenAI function format
- Handling API calls and processing responses
- Implementing the step function called by reasoning algorithms
- Managing error handling and response truncation

```mermaid
classDiagram
    class base_env {
        +check_success()
        +to_json()
        +restart()
        +get_score()
        +step()
    }
    
    class rapidapi_wrapper {
        +tool_root_dir
        +toolbench_key
        +rapidapi_key
        +functions
        +tool_names
        +cate_names
        +input_description
        +max_observation_length
        +__init__(query_json, tool_descriptions, retriever, args, process_id)
        +build_tool_description(data_dict)
        +retrieve_rapidapi_tools(query, top_k, jsons_path)
        +fetch_api_json(query_json)
        +api_json_to_openai_json(api_json, standard_tool_name)
        +step(action_name, action_input)
        +_step(action_name, action_input)
    }
    
    base_env <|-- rapidapi_wrapper
```

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:55-389]()

### Tool Processing and API Calls

The pipeline includes mechanisms for standardizing tool descriptions, making API calls, and processing responses:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Tool Description Processing | Converts tool descriptions to a standard format usable by models | `get_white_list`, `build_tool_description` |
| API JSON to Function Format | Converts API specifications to function calling format | `api_json_to_openai_json` |
| API Call Handling | Makes API calls and processes responses | `_step` |
| Response Compression | Truncates or filters API responses to fit context limits | `max_observation_length`, `observ_compress_method` |
| Error Handling | Manages API errors, rate limits, and other issues | Status code system in `_step` |

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:27-53](), [toolbench/inference/Downstream_tasks/rapidapi.py:131-388](), [toolbench/inference/server.py:95-165]()

## Inference Methods

The pipeline supports different reasoning methods for inference:

### Chain of Thought (CoT)

Chain of Thought is a sequential reasoning approach that follows a linear path of thought → action → observation → thought. It's implemented in the `single_chain` class.

Key characteristics:
- Sequential reasoning with a single path
- Simpler execution flow
- Limited exploration of the solution space
- Takes a `pass_at` parameter to determine the number of reasoning steps

Usage:
```
--method CoT@1  # CoT with 1 pass
```

### Depth-First Search (DFS)

DFS is a tree-based reasoning method that explores multiple potential action paths to find the best solution. It's implemented in the `DFS_tree_search` class.

Key characteristics:
- Maintains a tree of states and actions
- Explores multiple paths in the solution space
- Uses beam search with a specified beam width
- Can include filtering of unproductive paths

Usage:
```
--method DFS_woFilter_w2  # DFS without filtering, beam width 2
```

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:445-482]()

## Pipeline Variants

The Inference Pipeline supports several variants for different use cases:

### Close-Domain Inference

In close-domain settings, the tools are predefined in the input query. The model chooses from this set of tools to solve the task.

Usage example:
```bash
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model toolllama \
    --method DFS_woFilter_w2 \
    --input_query_file data/instruction/inference_query_demo.json \
    --output_answer_file $OUTPUT_DIR
```

Sources: [toolbench/inference/qa_pipeline.py:1-34](), [scripts/inference_toolllama_pipeline.sh:1-18]()

### Open-Domain Inference

In open-domain settings, relevant tools are retrieved based on the query using a retriever. This allows the model to access a much larger set of tools.

Key differences:
- Uses a retrieval model to find relevant APIs
- Adds a `retrieve_rapidapi_tools` step to the pipeline
- Requires additional parameters for the retriever

Usage example:
```bash
python toolbench/inference/qa_pipeline_open_domain.py \
    --tool_root_dir data/toolenv/tools/ \
    --corpus_tsv_path data/retrieval/G1/corpus.tsv \
    --retrieval_model_path retrieval_model \
    --retrieved_api_nums 5 \
    --backbone_model toolllama \
    --method DFS_woFilter_w2 \
    --input_query_file data/instruction/inference_query_demo_open_domain.json
```

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:138-155](), [scripts/inference_toolllama_lora_pipeline_open_domain.sh:1-23]()

## Supported Models

The pipeline supports different backbone models for inference:

| Model | Description | Configuration |
|-------|-------------|---------------|
| ToolLLaMA | LLaMA model fine-tuned for tool use | `--backbone_model toolllama --model_path toolllama` |
| ToolLLaMA-LoRA | Parameter-efficient fine-tuned model | `--backbone_model toolllama --lora --lora_path toolllama_lora` |
| ChatGPT | Using OpenAI's function calling API | `--backbone_model chatgpt_function --openai_key $OPENAI_KEY` |
| Davinci | Using OpenAI's text completion API | `--backbone_model davinci --openai_key $OPENAI_KEY` |

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:400-412](), [scripts/inference_toolllama_pipeline.sh:1-18](), [scripts/inference_toolllama_lora_pipeline.sh:1-20](), [scripts/inference_davinci_pipeline.sh:1-16](), [scripts/inference_chatgpt_pipeline.sh:1-17]()

## Configuration Parameters

The pipeline accepts numerous configuration parameters to customize its behavior:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--backbone_model` | Model type to use (toolllama, chatgpt_function, davinci) | toolllama |
| `--model_path` | Path to the model weights | - |
| `--lora` | Whether to use LoRA fine-tuning | False |
| `--lora_path` | Path to LoRA weights | - |
| `--max_observation_length` | Maximum length of API responses | 1024 |
| `--max_sequence_length` | Maximum model sequence length | 8192 |
| `--observ_compress_method` | Method to compress observations (truncate, filter, random) | truncate |
| `--method` | Reasoning method to use | CoT@1 |
| `--input_query_file` | Path to input queries | - |
| `--output_answer_file` | Path to save outputs | - |
| `--toolbench_key` | API key for ToolBench service | - |
| `--rapidapi_key` | API key for RapidAPI service | - |
| `--use_rapidapi_key` | Whether to use RapidAPI key | False |
| `--retrieved_api_nums` | Number of APIs to retrieve (open-domain only) | 5 |

Sources: [toolbench/inference/qa_pipeline.py:11-28]()

## Execution Flow

The complete execution flow of the inference pipeline:

```mermaid
flowchart TD
    Start["Start Pipeline"] --> ParseArgs["Parse Arguments"]
    ParseArgs --> CreateRunner["Create pipeline_runner"]
    CreateRunner --> GenerateTasks["Generate Task List"]
    GenerateTasks --> InitModel["Initialize Backbone Model"]
    
    subgraph "For Each Task"
        InitModel --> PrepEnv["Prepare Environment"]
        PrepEnv --> RetrieveTools["Retrieve Tools (if open-domain)"]
        RetrieveTools --> ConvertFuncs["Convert Tool Descriptions to Functions"]
        ConvertFuncs --> InitAlgorithm["Initialize Reasoning Algorithm"]
        
        subgraph "Reasoning Loop"
            InitAlgorithm --> GenAction["Generate Action"]
            GenAction --> CheckAction{Is Action 'Finish'?}
            
            CheckAction -->|"No"| ExecTool["Execute Tool Call"]
            ExecTool --> ProcessResp["Process API Response"]
            ProcessResp --> TruncResp["Truncate Response"]
            TruncResp --> GenAction
            
            CheckAction -->|"Yes"| CheckFinish{Return Type?}
            CheckFinish -->|"give_up_and_restart"| Restart["Restart"]
            Restart --> InitAlgorithm
            
            CheckFinish -->|"give_answer"| SaveAnswer["Save Final Answer"]
        end
        
        SaveAnswer --> OutputResult["Output Result to File"]
    end
    
    OutputResult --> End["End Pipeline"]
```

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:483-552](), [toolbench/inference/Downstream_tasks/rapidapi.py:280-388]()

## Usage Examples

### Basic Close-Domain Inference

```bash
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model toolllama \
    --model_path toolllama \
    --method DFS_woFilter_w2 \
    --input_query_file data/instruction/inference_query_demo.json \
    --output_answer_file data/answer/toolllama_dfs \
    --toolbench_key $TOOLBENCH_KEY
```

### Open-Domain Inference with ToolLLaMA-LoRA

```bash
python toolbench/inference/qa_pipeline_open_domain.py \
    --tool_root_dir data/toolenv/tools/ \
    --corpus_tsv_path data/retrieval/G1/corpus.tsv \
    --retrieval_model_path retrieval_model \
    --retrieved_api_nums 5 \
    --backbone_model toolllama \
    --model_path huggyllama/llama-7b \
    --lora \
    --lora_path toolllama_lora \
    --method DFS_woFilter_w2 \
    --input_query_file data/instruction/inference_query_demo_open_domain.json \
    --output_answer_file data/answer/toolllama_lora_open_domain \
    --toolbench_key $TOOLBENCH_KEY
```

Sources: [scripts/inference_toolllama_pipeline.sh:1-18](), [scripts/inference_toolllama_lora_pipeline_open_domain.sh:1-23]()

---

