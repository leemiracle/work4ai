# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/ToolLLaMA-logo.png](assets/ToolLLaMA-logo.png)
- [assets/ToolLLaMA.png](assets/ToolLLaMA.png)
- [assets/comparison.png](assets/comparison.png)
- [assets/overview.png](assets/overview.png)
- [assets/paper.pdf](assets/paper.pdf)
- [assets/toolbench-demo.mp4](assets/toolbench-demo.mp4)
- [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv](toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv)

</details>



ToolBench is a comprehensive open-source framework for developing and evaluating large language models (LLMs) with general tool-use capabilities. It enables LLMs to effectively use thousands of real-world APIs by providing a full pipeline from data collection to model training, inference, and evaluation.

This page provides a high-level overview of the ToolBench system architecture, key components, and their interrelationships. For specific details about individual components, refer to their dedicated wiki pages.

## System Architecture

The ToolBench framework consists of four major components:

```mermaid
flowchart TD
    subgraph "ToolBench Framework"
        DataCollection["Data Collection"] --> ModelTraining["Training Infrastructure"]
        DataCollection --> EvalData["Evaluation Data"]
        ModelTraining --> ToolLLaMA["ToolLLaMA Models"]
        ToolLLaMA --> InferencePipeline["Inference Pipeline"]
        EvalData --> ToolEval["ToolEval"]
        InferencePipeline --> ToolEval
    end
    
    User["User Queries"] ---> InferencePipeline
    InferencePipeline ---> ExternalAPIs["External APIs (RapidAPI)"]
    ExternalAPIs ---> InferencePipeline
    InferencePipeline ---> Responses["Responses"]
```

Sources: [README.md:30-70]()

### Data Flow

The following diagram illustrates how data flows through the ToolBench system during both training and inference:

```mermaid
flowchart LR
    subgraph "Data Collection"
        RapidAPI["API Collection (16464 APIs)"] --> Instructions["Instruction Generation"]
        Instructions --> Annotation["Answer Annotation with DFSDT"]
        Annotation --> TrainingData["Training/Evaluation Data"]
    end
    
    subgraph "Training"
        TrainingData --> Preprocessing["Data Preprocessing"]
        Preprocessing --> Training["Fine-tuning (train_mem.py/train_lora.py)"]
        Training --> Models["ToolLLaMA Models"]
    end
    
    subgraph "Inference"
        UserQuery["User Query"] --> QAPipeline["QA Pipeline (qa_pipeline.py)"]
        QAPipeline --> ToolRetrieval["Tool Retrieval (optional)"]
        ToolRetrieval --> LLMReasoningPlan["LLM Reasoning & Planning"]
        LLMReasoningPlan --> ToolExecution["Tool Execution (RapidAPI)"]
        ToolExecution --> FinalAnswer["Final Answer Generation"]
    end
    
    subgraph "Evaluation"
        EvalQueries["Evaluation Queries"] --> ModelPredictions["Model Predictions"]
        ModelPredictions --> PassRateEval["Pass Rate Evaluation"]
        ModelPredictions --> PreferenceEval["Preference Evaluation"]
        PassRateEval --> Metrics["Evaluation Metrics"]
        PreferenceEval --> Metrics
    end
    
    TrainingData --> EvalQueries
    Models --> LLMReasoningPlan
```

Sources: [README.md:50-110]()

## Key Components

### 1. Data Collection

ToolBench includes a comprehensive data collection pipeline that creates high-quality instruction-tuning data:

```mermaid
flowchart TD
    subgraph "Data Collection Pipeline"
        RapidAPI["API Collection\n(16464 REST APIs)"] --> APIPreprocessing["API Documentation Preprocessing"]
        
        APIPreprocessing --> InstructionGen["Instruction Generation"]
        InstructionGen --> SingleTool["Single-tool Scenarios (G1)"]
        InstructionGen --> MultiTool["Multi-tool Scenarios (G2/G3)"]
        
        SingleTool --> DFSDT["Depth-First Search\nDecision Tree (DFSDT)"]
        MultiTool --> DFSDT
        
        DFSDT --> Reasoning["Reasoning Processes"]
        DFSDT --> ToolCalls["Tool Execution"]
        DFSDT --> ToolResults["Execution Results"]
        DFSDT --> FinalAnswers["Final Answers"]
        
        Reasoning --> DataFormat["JSON Data Files"]
        ToolCalls --> DataFormat
        ToolResults --> DataFormat
        FinalAnswers --> DataFormat
    end
```

The data collection involves several components:
- **API Collection**: 16,464 REST APIs from RapidAPI
- **Instruction Generation**: Creation of diverse instructions for both single-tool and multi-tool scenarios
- **Answer Annotation**: Using DFSDT (Depth-First Search Decision Tree) method to generate answers with reasoning traces
- **Data Organization**: Structured as G1 (single-tool), G2 (intra-category multi-tool), and G3 (intra-collection multi-tool)

Sources: [README.md:94-116](), [README.md:118-146]()

### 2. ToolLLaMA Models

ToolBench includes models fine-tuned on the collected data:

```mermaid
flowchart TD
    subgraph "Model Training"
        PreprocessData["Preprocess Data\n(preprocess_toolllama_data.py)"] --> TrainingData["Training Data\n(toolllama_G123_dfs_train.json)"]
        TrainingData --> Training["Training Methods"]
        
        Training --> FullFinetuning["Full Fine-tuning\n(train_mem.py)"]
        Training --> LoRAFinetuning["LoRA Fine-tuning\n(train_lora.py)"]
        
        FullFinetuning --> ToolLLaMA["ToolLLaMA Models"]
        LoRAFinetuning --> ToolLLaMALoRA["ToolLLaMA-LoRA Models"]
    end
```

The main model variants include:
- **ToolLLaMA-2-7b-v2**: Trained on latest data version
- **ToolLLaMA-7b-v1** and **ToolLLaMA-7b-LoRA-v1**: Trained on earlier data versions
- **Tool Retriever**: For retrieving relevant tools in open-domain settings

Sources: [README.md:148-150](), [README.md:208-239](), [README.md:248-276]()

### 3. Inference Pipeline

The inference pipeline enables the models to use tools to solve user queries:

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        UserQuery["User Query"] --> Pipeline["QA Pipeline\n(qa_pipeline.py)"]
        
        Pipeline --> ToolRetrieval["Tool Retrieval\n(qa_pipeline_open_domain.py)"]
        ToolRetrieval --> Reasoning["Model Reasoning"]
        
        Pipeline --> Reasoning
        Reasoning --> Algorithm["Inference Algorithm"]
        
        Algorithm --> DFS["Depth-First Search\n(DFS_woFilter_w2)"]
        Algorithm --> CoT["Chain of Thought"]
        
        DFS --> ToolExecution["Tool Execution\n(rapidapi_wrapper)"]
        CoT --> ToolExecution
        
        ToolExecution --> APIService["RapidAPI Service"] 
        APIService --> APIResponse["API Response"]
        APIResponse --> ObservationProcessing["Observation Processing"]
        ObservationProcessing --> NextAction["Next Action Decision"]
        NextAction --> ToolExecution
        NextAction --> FinalAnswer["Final Answer Generation"]
    end
```

The inference pipeline supports:
- **Single-tool and multi-tool inference**: Using `qa_pipeline.py`
- **Open-domain inference**: Using `qa_pipeline_open_domain.py` with the API retriever
- **Multiple inference algorithms**: Including DFS (depth-first search) and CoT (chain of thought)
- **Web server interface**: For interactive usage via `toolbench_server.py`

Sources: [README.md:284-331](), [README.md:464-507]()

### 4. ToolEval

ToolEval is a comprehensive evaluation framework for assessing tool-using LLMs:

```mermaid
flowchart TD
    subgraph "ToolEval"
        EvalData["Evaluation Data"] --> ModelPredictions["Model Predictions"]
        ModelPredictions --> Evaluations["Evaluation Methods"]
        
        Evaluations --> PassRate["Pass Rate Evaluation\n(eval_pass_rate.py)"]
        Evaluations --> Preference["Preference Evaluation\n(eval_preference.py)"]
        
        PassRate --> SuccessRate["% of Successfully\nCompleted Instructions"]
        Preference --> WinRate["Win Rate vs Reference Model\n(ChatGPT-ReACT)"]
        
        SuccessRate --> Leaderboard["Evaluation Leaderboard"]
        WinRate --> Leaderboard
    end
```

ToolEval includes two main evaluation metrics:
- **Pass Rate**: Percentage of instructions successfully completed with limited API calls
- **Preference/Win Rate**: Model performance compared to a reference model (typically ChatGPT-ReACT)

Sources: [README.md:506-522](), [README.md:516-534](), [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv:1-11]()

## Key Concepts and Terminology

| Term | Description |
|------|-------------|
| **DFSDT** | Depth-First Search Decision Tree - An approach for planning and reasoning that improves the annotation efficiency for complex instructions |
| **G1** | Single-tool scenarios in the dataset |
| **G2** | Intra-category multi-tool scenarios in the dataset |
| **G3** | Intra-collection multi-tool scenarios in the dataset |
| **Tool Retriever** | Component that retrieves relevant APIs based on user queries for open-domain tool use |
| **ToolLLaMA** | The fine-tuned LLaMA model with tool-use capabilities |
| **LoRA** | Low-Rank Adaptation - A parameter-efficient fine-tuning technique |
| **RapidAPI** | The platform hosting the real-world APIs used in ToolBench |
| **Pass Rate** | Evaluation metric measuring instruction completion success |
| **Win Rate** | Evaluation metric comparing model performance to a reference model |

Sources: [README.md:60-70](), [README.md:140-145](), [README.md:516-522]()

## Tool-Augmented Reasoning Process

The core of ToolBench's functionality is the tool-augmented reasoning process:

```mermaid
flowchart TD
    subgraph "Tool-Augmented Reasoning"
        Query["User Query"] --> ModelProcessing["ToolLLaMA Processing"]
        
        ModelProcessing --> ThoughtGeneration["Thought Generation"]
        ThoughtGeneration --> ActionPlanning["Action Planning"]
        ActionPlanning --> ToolExecution["Tool Execution"]
        ToolExecution --> ObservationAnalysis["Observation Analysis"]
        ObservationAnalysis --> ThoughtGeneration
        
        ThoughtGeneration --> FinalAnswerGeneration["Final Answer Generation"]
    end
    
    subgraph "Tool Execution Flow"
        ToolSelection["Tool Selection"] --> ParameterGeneration["Parameter Generation"]
        ParameterGeneration --> APICall["API Call Execution"]
        APICall --> ResponseProcessing["Response Processing"]
        ResponseProcessing --> NextStepDecision["Next Step Decision"]
    end
    
    ToolExecution --> ToolSelection
    NextStepDecision --> ThoughtGeneration
```

This process involves:
1. The model generating thoughts about how to approach the user query
2. Planning actions based on available tools
3. Executing tools (API calls) and observing results
4. Using observations to update thoughts and plan next actions
5. Ultimately generating a final answer that integrates all tool-based information

Sources: [README.md:102-116]()

## Repository Structure

The ToolBench repository is organized as follows:

| Directory/File | Purpose |
|----------------|---------|
| `toolbench/train/` | Contains training scripts (`train_mem.py` for full fine-tuning, `train_lora.py` for LoRA) |
| `toolbench/inference/` | Inference pipeline components including `qa_pipeline.py`, `qa_pipeline_open_domain.py`, and `toolbench_server.py` |
| `toolbench/tooleval/` | Evaluation framework with scripts for pass rate and preference evaluation |
| `toolbench/retrieval/` | Tool retriever implementation including training and inference code |
| `preprocess/` | Data preprocessing scripts for preparing training and retrieval data |
| `data/` | Contains training data, tool environments, and evaluation data |
| `data/toolenv/tools/` | Tool environment data including API documentation and examples |
| `data/instruction/` | Instruction data organized by scenario types (G1, G2, G3) |
| `data/answer/` | Solution path annotations with reasoning traces |

Sources: [README.md:118-146](), [README.md:208-239](), [README.md:248-276](), [README.md:284-331]()

## Overall Processing Flow

The complete end-to-end flow from data to evaluation is shown below:

```mermaid
flowchart TD
    subgraph "Data Collection & Preparation"
        APICollection["RapidAPI APIs\n(16,464 APIs)"] --> InstructionGeneration["Instruction Generation"]
        InstructionGeneration --> AnnotationDFSDT["Answer Annotation with DFSDT"]
        AnnotationDFSDT --> DataSplit["Data Splitting (Train/Eval/Test)"]
    end
    
    subgraph "Model Training"
        DataSplit --> Preprocessing["Data Preprocessing\n(preprocess_toolllama_data.py)"]
        Preprocessing --> TrainingScripts["Training Scripts"]
        TrainingScripts --> FullFinetuning["Full Fine-tuning\n(train_mem.py)"]
        TrainingScripts --> LoRAFinetuning["LoRA Fine-tuning\n(train_lora.py)"]
        FullFinetuning --> Models["ToolLLaMA Models"]
        LoRAFinetuning --> Models
    end
    
    subgraph "Retriever Training"
        DataSplit --> RetrieverPreprocessing["Retriever Data Preprocessing"]
        RetrieverPreprocessing --> RetrieverTraining["Retriever Training\n(retrieval/train.py)"]
        RetrieverTraining --> Retriever["Tool Retriever Model"]
    end
    
    subgraph "Inference"
        UserQuery["User Query"] --> IsClosed{"Closed-domain?"}
        IsClosed -->|Yes| ClosedDomainPipeline["QA Pipeline\n(qa_pipeline.py)"]
        IsClosed -->|No| OpenDomainPipeline["Open-domain QA Pipeline\n(qa_pipeline_open_domain.py)"]
        OpenDomainPipeline --> Retriever
        Retriever --> RetrievedTools["Retrieved Tools"]
        RetrievedTools --> OpenDomainPipeline
        ClosedDomainPipeline --> Models
        OpenDomainPipeline --> Models
        Models --> InferenceAlgorithm{"Inference Algorithm"}
        InferenceAlgorithm -->|DFS| DFSAlgorithm["DFS_woFilter_w2"]
        InferenceAlgorithm -->|CoT| CoTAlgorithm["Chain-of-Thought"]
        DFSAlgorithm --> ToolExecution["Tool Execution\n(rapidapi_wrapper)"]
        CoTAlgorithm --> ToolExecution
    end
    
    subgraph "Evaluation"
        TestInstruction["Test Instructions"] --> ModelAnswers["Model Answers"]
        ModelAnswers --> PassRateEval["Pass Rate Evaluation\n(eval_pass_rate.py)"]
        ModelAnswers --> PreferenceEval["Preference Evaluation\n(eval_preference.py)"]
        PassRateEval --> EvalMetrics["Evaluation Metrics"]
        PreferenceEval --> EvalMetrics
    end
    
    DataSplit --> TestInstruction
    ToolExecution --> ModelAnswers
```

Sources: [README.md:50-146](), [README.md:196-331](), [README.md:516-552]()

## Summary

ToolBench provides a comprehensive framework for developing, training, and evaluating LLMs with tool-use capabilities. It addresses the full lifecycle from data collection through model training to evaluation, with a particular focus on enabling models to effectively interact with real-world APIs.

The key innovation of ToolBench is its approach to generating high-quality instruction-tuning data using the DFSDT method, which enhances the planning and reasoning capabilities of LLMs for complex tool-use scenarios. This enables ToolLLaMA models to match or exceed the performance of proprietary models like ChatGPT in tool-use tasks.

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [toolbench/tooleval/README.md](toolbench/tooleval/README.md)
- [toolbench/tooleval/README_ZH.md](toolbench/tooleval/README_ZH.md)
- [toolbench/tooleval/evaluators/registered_cls/utils.py](toolbench/tooleval/evaluators/registered_cls/utils.py)
- [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv](toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv)

</details>



This page defines the core concepts and terminology used throughout the ToolBench project. It provides detailed explanations of the fundamental components, algorithms, data structures, and evaluation metrics that make up the system. For details on the physical organization of files in the repository, see [Repository Structure](#1.2).

## Core System Components

### ToolBench Framework

ToolBench is a comprehensive framework for developing and evaluating large language models with general tool-use capabilities. The framework consists of four primary integrated systems:

```mermaid
graph TD
    classDef mainComponent stroke-width:2px, stroke:#333;
    
    TB["ToolBench Framework"] --> DC["Data Collection System"]
    TB --> TL["ToolLLM/ToolLLaMA Models"]
    TB --> IP["Inference Pipeline"]
    TB --> TE["ToolEval System"]
    
    DC --> RapidAPI["RapidAPI Collection"]
    DC --> InstGen["Instruction Generation"]
    DC --> DFSDT["Answer Annotation with DFSDT"]
    
    IP --> SingleTool["qa_pipeline.py (Single/Multi Tool)"]
    IP --> OpenDomain["qa_pipeline_open_domain.py"]
    IP --> Server["toolbench_server.py (Web Interface)"]
    
    TL --> FullModel["Full Fine-tuned Models"]
    TL --> LoRAModel["LoRA Fine-tuned Models"]
    
    TE --> PassRate["eval_pass_rate.py"]
    TE --> Preference["eval_preference.py"]
    TE --> Leaderboard["Visualization System"]
    
    class TB,DC,TL,IP,TE mainComponent;
```

Sources: 
- [README.md:16-24](README.md)
- [README.md:57-63](README.md)

### ToolLLM and ToolLLaMA

ToolLLM refers to the general concept of large language models fine-tuned for tool use, while ToolLLaMA is the specific implementation based on the LLaMA architecture:

| Model Name | Base Model | Fine-tuning Method | Size | Module |
|------------|------------|-------------------|------|--------|
| ToolLLaMA-2-7b-v2 | LLaMA-2-7b | Full fine-tuning | 7B | Latest model with strongest tool-use capabilities |
| ToolLLaMA-7b-v1 | LLaMA-7b | Full fine-tuning | 7B | Initial release with reduced API hallucination |
| ToolLLaMA-7b-LoRA-v1 | LLaMA-7b | Parameter-efficient (LoRA) | 7B+ adapters | Lightweight adaptation |

Sources:
- [README.md:48](README.md)
- [README.md:148-150](README.md)

### Data Organization

The ToolBench dataset is organized into three complexity groups:

1. **G1**: Single-tool scenarios requiring one API from one tool
2. **G2**: Intra-category multi-tool scenarios requiring multiple APIs from the same category
3. **G3**: Intra-collection multi-tool scenarios requiring APIs from different categories

```mermaid
graph TD
    subgraph "Data Organization"
        G1["G1: Single-Tool"] --> G1_inst["G1_instruction: Instruction variations"]
        G1 --> G1_tool["G1_tool: Tool variations"]
        G1 --> G1_cat["G1_category: Category variations"]
        
        G2["G2: Intra-Category Multi-Tool"] --> G2_inst["G2_instruction: Instruction variations"]
        G2 --> G2_cat["G2_category: Category variations"]
        
        G3["G3: Intra-Collection Multi-Tool"] --> G3_inst["G3_instruction: Instruction variations"]
    end
```

Sources:
- [README.md:139-145](README.md)
- [README.md:621-649](README.md)

### Inference Pipeline

The inference pipeline manages the process of taking user queries, generating tool execution plans, calling APIs, and producing responses. The key inference modules include:

1. `qa_pipeline.py`: Core inference pipeline for single and multi-tool scenarios
2. `qa_pipeline_open_domain.py`: Extended pipeline with API retrieval for open-domain scenarios
3. `toolbench_server.py`: Web server interface for interactive use

Sources:
- [README.md:285-311](README.md)
- [README.md:319-335](README.md)
- [README.md:480-498](README.md)

### ToolEval Framework

ToolEval is the evaluation system for assessing tool-using models. It includes:

1. `eval_pass_rate.py`: Calculates success rates on task completion
2. `eval_preference.py`: Compares different models' outputs for the same query
3. Leaderboard visualization for presenting results

Sources:
- [toolbench/tooleval/README.md:5-10](toolbench/tooleval/README.md)
- [README.md:505-515](README.md)

## Tool and API Concepts

### RapidAPI and Tool Organization

RapidAPI is the platform from which ToolBench collects its tools and APIs. The hierarchical structure of tools in the repository is:

```mermaid
graph TD
    RP["RapidAPI Platform"] --> Categories["Categories (49)"]
    Categories --> Tools["Tools (3,451)"]
    Tools --> APIs["APIs (16,464)"]
    
    subgraph "Example Hierarchy"
        Sports["Category: Sports"] --> Basketball["Tool: Basketball"]
        Basketball --> GetStats["API: get_player_stats"]
        Basketball --> GetTeam["API: get_team_info"]
    end
    
    subgraph "File Organization in data/toolenv/"
        JSONDoc["Tool JSON Documentation"] --> ToolDesc["tool_description"]
        JSONDoc --> ToolName["tool_name"]
        JSONDoc --> APIList["api_list"]
        JSONDoc --> StandardizedName["standardized_name"]
        
        Tools --> CodeImpl["api.py Implementation"]
    end
```

Sources:
- [README.md:65-66](README.md)
- [README.md:95-101](README.md)
- [README.md:390-433](README.md)

### API Documentation Format

Each tool in ToolBench is documented using a standardized JSON format that includes:

```json
{
    "tool_description": "Description of the tool's purpose",
    "tool_name": "Human-readable name",
    "title": "Display title",
    "api_list": [
        {
            "name": "function_name",
            "url": "API endpoint URL",
            "description": "What this API does",
            "method": "HTTP method (GET/POST)",
            "required_parameters": [],
            "optional_parameters": []
        }
    ],
    "standardized_name": "machine_friendly_name"
}
```

Sources:
- [README.md:390-408](README.md)

## Inference Algorithms

### DFSDT (Depth-First Search based Decision Tree)

DFSDT is a novel algorithm developed for ToolBench that enhances the planning and reasoning ability of LLMs. It uses a depth-first search approach to explore possible solution paths through a decision tree structure.

```mermaid
flowchart TD
    subgraph "DFSDT Algorithm"
        I["Instruction"] --> R["Root: Initial Thought"]
        R --> P1["Path 1: Plan API Call"]
        R --> P2["Path 2: Alternative Plan"]
        
        P1 --> E1["Execute API"]
        E1 --> O1["Observe Results"]
        O1 --> U1["Update Thought"]
        U1 --> N1["Next API Call"]
        N1 --> FA["Final Answer"]
        
        P2 --> E2["Execute Different API"]
        E2 --> O2["No Useful Results"]
        O2 --> Backtrack["Backtrack to Root"]
        Backtrack --> P1
    end
```

Key characteristics of DFSDT:
- Explores multiple potential solution paths
- Backtracks when a path fails to yield useful results
- Creates a hierarchical decision tree of reasoning steps
- Significantly improves annotation efficiency for complex multi-tool instructions

Sources:
- [README.md:67](README.md)
- [README.md:109-116](README.md)

### Chain of Thought (CoT)

Chain of Thought is a sequential reasoning approach that guides the model through a step-by-step process:

1. Understand the instruction
2. Plan API calls sequentially
3. Execute one call at a time
4. Use the result to inform the next step
5. Generate a final answer

Sources:
- [README.md:285-297](README.md)
- [README.md:335-347](README.md)

## Data Flow Throughout the System

The overall data flow in ToolBench connects the different components:

```mermaid
sequenceDiagram
    participant User
    participant QP as qa_pipeline.py
    participant LLM as ToolLLaMA/ChatGPT
    participant TE as Tool Environment
    
    User->>QP: Query
    QP->>LLM: Process Query
    
    loop DFSDT Reasoning
        LLM->>QP: Plan API Call
        QP->>TE: Execute API
        TE->>QP: API Response
        QP->>LLM: Process Response
        LLM-->>LLM: Update Reasoning
    end
    
    LLM->>QP: Final Answer
    QP->>User: Response
```

Sources:
- [README.md:285-311](README.md)

## Tool Retrieval System

The tool retrieval system enables open-domain tool use by matching queries to relevant tools from the entire collection:

1. Trained using `toolbench/retrieval/train.py` on query-API pairs
2. Used in `qa_pipeline_open_domain.py` to retrieve relevant tools for a query
3. Ranks APIs by relevance and selects the top-k for the model to use

Sources:
- [README.md:175-196](README.md)
- [README.md:319-335](README.md)

## Evaluation Metrics

### Pass Rate

Pass Rate measures the proportion of instructions successfully completed within a limited number of API calls:

```
Pass Rate = (Number of successfully completed instructions / Total number of instructions) × 100%
```

Key characteristics:
- Evaluated using `toolbench/tooleval/eval_pass_rate.py`
- Assesses models' ability to correctly use tools to solve tasks
- Shows high agreement (87.1%) with human evaluators

Sources:
- [toolbench/tooleval/README.md:6](toolbench/tooleval/README.md)
- [README.md:507](README.md)
- [README.md:575-592](README.md)

### Preference and Win Rate

Preference evaluation compares two models' answers for the same instruction:

1. The evaluator is given a query and two candidate answers
2. The evaluator determines which answer is better based on predefined criteria
3. Win Rate is calculated as the percentage of times a model's answers are preferred over a reference model

```
Win Rate = (Number of wins / Total number of comparisons) × 100%
```

Key characteristics:
- Implemented in `toolbench/tooleval/eval_preference.py`
- Uses ChatGPT as an automatic evaluator
- Shows high agreement (80.3%) with human evaluators
- Reference model is typically ChatGPT-ReACT

Sources:
- [toolbench/tooleval/README.md:7-8](toolbench/tooleval/README.md)
- [README.md:508-509](README.md)
- [README.md:594-613](README.md)

### Evaluation Datasets

Evaluation is performed across six test subsets that represent different complexity levels:

| Test Set | Description | Purpose |
|----------|-------------|---------|
| G1_instruction | Single-tool | Tests variation in instructions with same tool |
| G1_tool | Single-tool | Tests variation in tools with similar instructions |
| G1_category | Single-tool | Tests variation in categories with similar instructions |
| G2_instruction | Intra-category multi-tool | Tests instruction variation for multiple tools in one category |
| G2_category | Intra-category multi-tool | Tests category variation for multi-tool instructions |
| G3_instruction | Intra-collection multi-tool | Tests instruction variation for tools across categories |

Sources:
- [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv:1-2](toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv)
- [README.md:621-649](README.md)

## Leaderboard System

The ToolEval leaderboard ranks models based on their Win Rate across the test sets, with higher percentages indicating better performance:

| Model | Average Win Rate | Best Test Set | Learning Method |
|-------|-----------------|---------------|----------------|
| GPT4-DFSDT | 70.4% | G3_instruction (71%) | DFSDT |
| ToolLLaMA-DFSDT-Retriever | 67.3% | G2_instruction (81.5%) | DFSDT + Retrieval |
| ChatGPT-DFSDT | 64.8% | G2_instruction (75%) | DFSDT |
| ToolLLaMA-DFSDT | 66.7% | G2_category (77%) | DFSDT |

Sources:
- [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv](toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv)
- [README.md:621-649](README.md)

## Mapping Between Natural Language and Code

```mermaid
graph TD
    subgraph "User Terminology"
        Query["User Query"]
        Tool["Tool"]
        API["API"]
        Answer["Final Answer"]
    end
    
    subgraph "Code Entities"
        QAPipeline["qa_pipeline.py"]
        ToolEnv["data/toolenv/tools/{category}/{tool_name}/"]
        APIJSON["data/toolenv/tools/{category}/{tool_name}.json"]
        APIImpl["data/toolenv/tools/{category}/{tool_name}/api.py"]
        DFSMethod["DFS_woFilter_w2 method parameter"]
        ModelPath["model_path parameter"]
    end
    
    Query --> QAPipeline
    Tool --> ToolEnv
    API --> APIJSON
    API --> APIImpl
    Answer --> QAPipeline
```

Sources:
- [README.md:285-311](README.md)
- [README.md:390-433](README.md)

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [requirements.txt](requirements.txt)
- [toolbench/retrieval/inference_example.py](toolbench/retrieval/inference_example.py)
- [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv](toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv)

</details>



This page documents the organization of the ToolBench repository, outlining the main directories and their purposes, key files, and how different components relate to each other. For information about the core concepts used throughout the project, see [Key Concepts and Terminology](#1.1).

## Overall Structure

The ToolBench repository is organized around several key components that support the development, training, and evaluation of tool-using language models. These components include data preparation utilities, model training infrastructure, inference pipelines, and evaluation frameworks.

```mermaid
flowchart TD
    subgraph "Repository Root"
        Root["ToolBench/"]
        Data["data/"]
        Toolbench["toolbench/"]
        Preprocess["preprocess/"]
        Requirements["requirements.txt"]
        README["README.md"]
        DS["ds_configs/"]
    end

    Root --> Data
    Root --> Toolbench
    Root --> Preprocess
    Root --> Requirements
    Root --> README
    Root --> DS

    subgraph "Data Directory"
        D_Inst["instruction/"]
        D_Answer["answer/"]
        D_ToolEnv["toolenv/"]
        D_Retrieval["retrieval/"]
        D_Test["test_instruction/"]
        D_TestIds["test_query_ids/"]
        D_TrainData["toolllama_G123_dfs_train.json"]
        D_EvalData["toolllama_G123_dfs_eval.json"]
    end

    Data --> D_Inst
    Data --> D_Answer
    Data --> D_ToolEnv
    Data --> D_Retrieval
    Data --> D_Test
    Data --> D_TestIds
    Data --> D_TrainData
    Data --> D_EvalData

    subgraph "Toolbench Directory"
        T_Train["train/"]
        T_Inference["inference/"]
        T_Retrieval["retrieval/"]
        T_ToolEval["tooleval/"]
    end

    Toolbench --> T_Train
    Toolbench --> T_Inference
    Toolbench --> T_Retrieval
    Toolbench --> T_ToolEval
```

Sources: [README.md:118-147](). This diagram shows the primary directories in the repository.

## Core Directories and Files

### Root Directory

The root directory contains:

- `README.md`: Project documentation and getting started guide
- `requirements.txt`: Dependencies required to run the codebase
- `ds_configs/`: DeepSpeed configuration files for distributed training
- `preprocess/`: Scripts for data preprocessing

Sources: [README.md:1-33](), [requirements.txt:1-30]()

### Data Directory

The `data/` directory contains datasets and resources for training, evaluating, and running the models:

| Subdirectory/File | Purpose |
|-------------------|---------|
| `instruction/` | Raw instruction data (query files) |
| `answer/` | Solution path annotations for instructions |
| `toolenv/` | Tool environment data (API JSONs, code, example responses) |
| `retrieval/` | Data used for API retrieval |
| `test_instruction/` | Test queries for evaluation |
| `test_query_ids/` | Query IDs for test instances |
| `retrieval_test_query_ids/` | Query IDs for retriever testing |
| `toolllama_G123_dfs_train.json` | Preprocessed training data |
| `toolllama_G123_dfs_eval.json` | Preprocessed evaluation data |

The data contains three main groups (G1, G2, G3) representing single-tool, intra-category multi-tool, and intra-collection multi-tool scenarios respectively.

Sources: [README.md:118-147]()

### Toolbench Directory

The `toolbench/` directory contains the core implementation code, organized into subdirectories by functionality:

```mermaid
flowchart TD
    subgraph "toolbench/"
        Train["train/"]
        Inference["inference/"]
        Retrieval["retrieval/"]
        ToolEval["tooleval/"]
    end

    subgraph "train/"
        TrainMem["train_mem.py"]
        TrainLora["train_lora.py"]
        Templates["conversation_template.py"]
    end

    subgraph "inference/"
        QAPipeline["qa_pipeline.py"]
        QAOpenDomain["qa_pipeline_open_domain.py"]
        ToolbenchServer["toolbench_server.py"]
        RapidAPI["rapidapi_wrapper.py"]
        Tools["Tool.py"]
    end

    subgraph "retrieval/"
        TrainRetriever["train.py"]
        InferRetriever["inference.py"]
        RetrieverModels["models.py"]
    end

    subgraph "tooleval/"
        EvalPassRate["eval_pass_rate.py"]
        EvalPreference["eval_preference.py"]
        Results["results/"]
    end

    Train --> TrainMem
    Train --> TrainLora
    Train --> Templates

    Inference --> QAPipeline
    Inference --> QAOpenDomain
    Inference --> ToolbenchServer
    Inference --> RapidAPI
    Inference --> Tools

    Retrieval --> TrainRetriever
    Retrieval --> InferRetriever
    Retrieval --> RetrieverModels

    ToolEval --> EvalPassRate
    ToolEval --> EvalPreference
    ToolEval --> Results
```

Sources: [README.md:152-266](), [README.md:279-335](), [README.md:505-546](), [toolbench/retrieval/inference_example.py:1-68]()

#### Training Component

The `train/` directory contains code for fine-tuning ToolLLaMA models:

- `train_mem.py`: Full parameter fine-tuning with optimized memory usage
- `train_lora.py`: Parameter-efficient fine-tuning using LoRA
- `conversation_template.py`: Templates for structuring model inputs/outputs

Sources: [README.md:207-239](), [README.md:244-276]()

#### Inference Component

The `inference/` directory houses the pipeline for executing tools with models:

- `qa_pipeline.py`: Core question-answering pipeline with tool execution
- `qa_pipeline_open_domain.py`: Extended pipeline for open-domain tool retrieval
- `toolbench_server.py`: Web server interface for the inference pipeline
- `rapidapi_wrapper.py`: Wrapper for interacting with RapidAPI services
- `Tool.py`: Tool representation and execution logic

Sources: [README.md:280-351](), [README.md:460-507]()

#### Retrieval Component

The `retrieval/` directory contains code for the API retrieval system:

- `train.py`: Training code for the retriever model
- `inference.py`: Retrieval model inference
- `models.py`: Model definitions for retrieval

Sources: [README.md:175-195](), [toolbench/retrieval/inference_example.py:1-68]()

#### Evaluation Component

The `tooleval/` directory contains the evaluation framework:

- `eval_pass_rate.py`: Code for evaluating pass rate metrics
- `eval_preference.py`: Code for evaluating preference/win rate metrics
- `results/`: Directory storing evaluation results and leaderboards

Sources: [README.md:505-546](), [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv:1-11]()

## Component Relationships

The following diagram illustrates how the different code components interact with each other and map to the high-level concepts in the ToolBench framework:

```mermaid
graph TB
    subgraph "Natural Language Space"
        ToolBench["ToolBench Framework"]
        ToolLLM["ToolLLM/ToolLLaMA"]
        DataCollection["Data Collection"]
        ToolEval["ToolEval"]
        InferencePipeline["Inference Pipeline"]
    end

    subgraph "Code Entity Space"
        Train["toolbench/train/train_mem.py<br/>toolbench/train/train_lora.py"]
        Preprocess["preprocess/preprocess_toolllama_data.py"]
        QAPipeline["toolbench/inference/qa_pipeline.py"]
        OpenDomain["toolbench/inference/qa_pipeline_open_domain.py"] 
        Retriever["toolbench/retrieval/train.py<br/>toolbench/retrieval/inference.py"]
        API["toolbench/inference/rapidapi_wrapper.py"]
        PassRate["toolbench/tooleval/eval_pass_rate.py"]
        Preference["toolbench/tooleval/eval_preference.py"]
        TrainData["data/toolllama_G123_dfs_train.json"]
        Server["toolbench/inference/toolbench_server.py"]
    end

    ToolBench --> ToolLLM
    ToolBench --> DataCollection
    ToolBench --> ToolEval
    ToolBench --> InferencePipeline

    ToolLLM --> Train
    DataCollection --> Preprocess
    InferencePipeline --> QAPipeline
    InferencePipeline --> OpenDomain
    InferencePipeline --> API
    InferencePipeline --> Server
    ToolEval --> PassRate
    ToolEval --> Preference

    Preprocess --> TrainData
    TrainData --> Train
    OpenDomain --> Retriever
    
    classDef naturalLang fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class ToolBench,ToolLLM,DataCollection,ToolEval,InferencePipeline naturalLang;
    class Train,Preprocess,QAPipeline,OpenDomain,Retriever,API,PassRate,Preference,TrainData,Server codeEntity;
```

Sources: [README.md:152-276](), [README.md:279-335](), [README.md:505-546]()

## Data Flow Through the System

The following diagram illustrates how data flows through the ToolBench system:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        RawData["Raw API Collection<br/>data/instruction/"]
        Preprocess["preprocess/preprocess_toolllama_data.py"]
        TrainData["data/toolllama_G123_dfs_train.json"]
    end

    subgraph "Model Training"
        TrainModule["toolbench/train/train_mem.py<br/>toolbench/train/train_lora.py"]
        ModelOutput["ToolLLaMA Model"]
    end

    subgraph "Inference"
        UserQuery["User Query"]
        QAPipeline["toolbench/inference/qa_pipeline.py"]
        OpenDomain["toolbench/inference/qa_pipeline_open_domain.py"]
        Retriever["toolbench/retrieval/inference.py"]
        APIWrapper["toolbench/inference/rapidapi_wrapper.py"]
        ToolExec["Tool Execution"]
        Response["Final Response"]
    end

    subgraph "Evaluation"
        TestData["data/test_instruction/"]
        EvalPassRate["toolbench/tooleval/eval_pass_rate.py"]
        EvalPreference["toolbench/tooleval/eval_preference.py"]
        Metrics["Evaluation Metrics"]
    end

    RawData --> Preprocess
    Preprocess --> TrainData
    TrainData --> TrainModule
    TrainModule --> ModelOutput
    
    UserQuery --> QAPipeline
    UserQuery --> OpenDomain
    OpenDomain --> Retriever
    Retriever --> OpenDomain
    QAPipeline --> APIWrapper
    OpenDomain --> APIWrapper
    APIWrapper --> ToolExec
    ToolExec --> QAPipeline
    ToolExec --> OpenDomain
    QAPipeline --> Response
    OpenDomain --> Response
    ModelOutput --> QAPipeline
    ModelOutput --> OpenDomain
    
    TestData --> QAPipeline
    QAPipeline --> EvalPassRate
    QAPipeline --> EvalPreference
    EvalPassRate --> Metrics
    EvalPreference --> Metrics
```

Sources: [README.md:196-204](), [README.md:207-239](), [README.md:284-335](), [README.md:505-546]()

## Preprocessing Infrastructure

The `preprocess/` directory contains scripts for preparing data:

- `preprocess_toolllama_data.py`: Processes raw annotations into training data
- `preprocess_retriever_data.py`: Processes data for training the retriever

Sources: [README.md:175-188](), [README.md:196-204]()

## Execution Flow for Key Operations

### Training Flow

1. Preprocess raw data using `preprocess/preprocess_toolllama_data.py`
2. Fine-tune models using either:
   - Full parameter fine-tuning: `toolbench/train/train_mem.py`
   - LoRA fine-tuning: `toolbench/train/train_lora.py`

### Inference Flow

1. For closed-domain (known APIs): Use `toolbench/inference/qa_pipeline.py`
2. For open-domain (unknown APIs):
   - Use `toolbench/inference/qa_pipeline_open_domain.py`
   - This incorporates tool retrieval via `toolbench/retrieval/inference.py`

### Evaluation Flow

1. Generate model predictions using inference pipelines
2. Evaluate pass rate using `toolbench/tooleval/eval_pass_rate.py`
3. Evaluate preferences using `toolbench/tooleval/eval_preference.py`

### Web Service Flow

1. Start server using `toolbench/inference/toolbench_server.py`
2. Handle requests from web clients
3. Process using the appropriate inference pipeline
4. Return streaming responses to clients

Sources: [README.md:467-503]()

## Configuration Files

The repository uses various configuration files:

- `ds_configs/`: DeepSpeed configurations for distributed training
- JSON configuration files for specific tool APIs in `data/toolenv/tools/`

Sources: [README.md:244-276](), [README.md:384-434]()

## Summary

The ToolBench repository is organized around four main components:
1. Data preparation and storage
2. Model training infrastructure
3. Inference pipelines for tool execution
4. Evaluation framework for model performance measurement

Each component has its dedicated directory within the `toolbench/` main module, with supporting data and preprocessing scripts in other top-level directories. The organization enables the end-to-end workflow of collecting data, training models, executing tools with these models, and evaluating their performance.

---

# Page: ToolLLaMA Models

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

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv](toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv)
- [toolbench/train/llama_condense_monkey_patch.py](toolbench/train/llama_condense_monkey_patch.py)

</details>



This page details the neural network architecture of ToolLLaMA, the foundation model developed in the ToolBench project that enables large language models to use tools effectively. For information on model variants and capabilities, see [ToolLLaMA Models](#2), and for training procedures, see [Training Infrastructure](#4).

## Architecture Overview

ToolLLaMA is based on the LLaMA architecture, specifically built upon LLaMA-7B and LLaMA-2-7B as foundation models. The architecture is a decoder-only transformer that has been fine-tuned on tool-use data while incorporating techniques to extend context length for handling complex tool interactions.

```mermaid
flowchart TB
    subgraph "ToolLLaMA Architecture"
        direction TB
        Input["Input Tokens"] --> Embedding["Token Embedding"]
        Embedding --> PositionEncoding["Position Encoding\n(Condensed RoPE)"]
        PositionEncoding --> Layers["Transformer Layers\n(32 layers for 7B model)"]
        Layers --> NormOutput["Final Layer Norm"]
        NormOutput --> Output["Output Logits"]
    end
    
    subgraph "Transformer Layer"
        direction TB
        In["Layer Input"] --> Attn["Self-Attention"]
        Attn --> AttnOut["Attention Output"]
        AttnOut --> Add1["Add & Norm"]
        Add1 --> FFN["Feed-Forward Network"]
        FFN --> Add2["Add & Norm"]
        Add2 --> Out["Layer Output"]
    end
    
    PositionEncoding -.-> Attn
```

Sources: [toolbench/train/llama_condense_monkey_patch.py:1-45]()

## Base Architecture

ToolLLaMA maintains the core architecture of LLaMA with the following key components:

- **Decoder-only transformer**: Uses a standard transformer decoder stack without an encoder
- **Pre-normalization**: Applies layer normalization before each sub-layer (attention and feed-forward)
- **SwiGLU activation**: Uses SwiGLU activation functions in the feed-forward network
- **Rotary Position Embedding (RoPE)**: Incorporates relative positional information directly into the attention computation

For the 7B parameter model, the architecture includes:

| Component | Specification |
|-----------|---------------|
| Layers | 32 transformer blocks |
| Hidden size | 4096 dimensions |
| Attention heads | 32 heads |
| Vocabulary size | 32,000 tokens |
| Sequence length | Extended from 2048 to 8192 tokens |

## Context Length Extension

One of the key architectural modifications in ToolLLaMA is the extension of context length from the original 2048 tokens to 8192 tokens. This extension is critical for tool-use scenarios, as the model needs to maintain context across multiple tool calls and their results.

```mermaid
flowchart LR
    subgraph "Context Length Extension"
        direction TB
        Base["Base LLaMA\n(2048 tokens)"] --> Condensed["Condensed RoPE\n(8192 tokens)"]
        Condensed --> VLong["Longer Tool-use Sequences"]
    end
    
    subgraph "Condensed RoPE Implementation"
        direction TB
        OrigPE["Original Position Embeddings"] --> Division["Position Index Division\nby Ratio Factor"] 
        Division --> FreqMod["Modified Frequency\nCalculation"]
        FreqMod --> NewRoPE["New RoPE Values"]
    end
```

Sources: [toolbench/train/llama_condense_monkey_patch.py:8-44]()

The context length extension is achieved through a technique called **Condensed Rotary Position Embedding** (Condensed RoPE), implemented in the `CondenseRotaryEmbedding` class. This approach:

1. Divides position indices by a ratio factor
2. Recalculates the frequency values based on these scaled positions
3. Effectively "condenses" the position embeddings to cover a longer span of tokens
4. Maintains the relative positional sensitivity of the original RoPE implementation but across a larger window

This technique allows the model to handle longer context without additional training or architectural changes beyond the position encoding modification.

## Model Variants

ToolLLaMA is available in two primary fine-tuning variants:

```mermaid
flowchart TB
    LLaMA["Base LLaMA/LLaMA-2\n(7B Parameters)"] --> FT["ToolLLaMA Full Fine-tuning"]
    LLaMA --> LoRA["ToolLLaMA LoRA Fine-tuning"]
    
    subgraph "Full Fine-tuning"
        FT --> AllParams["All Parameters Updated\n(7B Parameters)"]
        AllParams --> FullModel["ToolLLaMA-7B/ToolLLaMA-2-7B"]
    end
    
    subgraph "LoRA Fine-tuning"
        LoRA --> LowRank["Low-Rank Adaptation\n(~5M Parameters)"]
        LowRank --> BaseModel["Base LLaMA Weights\n(Frozen)"]
        LowRank --> AdapterWeights["LoRA Adapter Weights\n(Trainable)"]
        BaseModel --> CombinedModel["ToolLLaMA-7B-LoRA"]
        AdapterWeights --> CombinedModel
    end
```

Sources: [README.md:149-150]()

### Full Fine-tuning

- Updates all parameters in the model
- Requires significant computational resources
- Results in standalone models that don't require the original LLaMA weights
- Released models: `ToolLLaMA-7b-v1`, `ToolLLaMA-2-7b-v1`, and `ToolLLaMA-2-7b-v2`

### LoRA Fine-tuning

- Uses Low-Rank Adaptation for parameter-efficient fine-tuning
- Only trains a small number of adapter parameters (typically ~0.1% of original model)
- Requires the original LLaMA weights at inference time
- Released model: `ToolLLaMA-7b-LoRA-v1`

## Integration with ToolBench Framework

The ToolLLaMA architecture is designed to work seamlessly within the broader ToolBench framework, particularly during inference with tool use.

```mermaid
flowchart TB
    subgraph "ToolBench QA System"
        UserQuery["User Query"] --> Pipeline["QA Pipeline"]
        Pipeline --> LLMComponent["ToolLLaMA Model"]
        LLMComponent --> ThoughtGeneration["Thought Generation"]
        ThoughtGeneration --> ActionPlanning["Action Planning"]
        ActionPlanning --> ToolExecution["Tool Execution"]
        ToolExecution --> ResponseObservation["Response Observation"]
        ResponseObservation --> ThoughtGeneration
        ThoughtGeneration --> FinalAnswer["Final Answer Generation"]
    end
    
    subgraph "ToolLLaMA Processing"
        InputPrompt["Tool-formatted Prompt"] --> TokenProcess["Tokenization"]
        TokenProcess --> ModelForward["Model Forward Pass"]
        ModelForward --> OutputLogits["Output Logits"]
        OutputLogits --> Sampling["Token Sampling"]
        Sampling --> GeneratedResponse["Generated Response"]
    end
```

Sources: [README.md:41-75](), [README.md:144-150]()

## Handling Tool API Formats

ToolLLaMA's architecture is optimized to process and generate text in specific formats required for tool use:

1. **Input Format**: The model accepts prompts that include:
   - User instructions
   - Available tool descriptions
   - Tool API documentation
   - Previous interactions and observations (for multi-turn reasoning)

2. **Output Format**: The model generates structured outputs that include:
   - Reasoning steps (thoughts)
   - API call decisions with parameters
   - Integration of API response observations
   - Final answers that synthesize tool interactions

This structured format handling is achieved through careful fine-tuning rather than explicit architectural changes, allowing the model to learn the patterns required for effective tool use.

## Performance Characteristics

The ToolLLaMA architecture demonstrates several performance characteristics relevant to its tool-use capabilities:

| Characteristic | Details |
|----------------|---------|
| Context utilization | Effectively utilizes the extended 8192 token context |
| API hallucination | Lower API hallucination rate than ChatGPT |
| Reasoning traces | Averages 4.0 reasoning steps per tool-use task |
| Multi-tool coordination | Capable of coordinating multiple tools in single task |

Sources: [README.md:11-12](), [README.md:41-48]()

## Code Implementation

The model architecture is primarily implemented through the following components:

1. **Base LLaMA Integration**: Uses Hugging Face's implementation of LLaMA/LLaMA-2
2. **Context Extension**: Implemented in `llama_condense_monkey_patch.py` which patches the rotary embeddings
3. **Model Training**: Implemented using training scripts derived from FastChat

The core context length extension is implemented through the `CondenseRotaryEmbedding` class, which replaces the original LLaMA rotary embeddings:

```python
# Key implementation from llama_condense_monkey_patch.py
def replace_llama_with_condense(ratio):
    transformers.models.llama.modeling_llama.LlamaRotaryEmbedding = partial(CondenseRotaryEmbedding, ratio=ratio)
```

Sources: [toolbench/train/llama_condense_monkey_patch.py:43-44]()

## Summary

ToolLLaMA's architecture builds on the LLaMA foundation model with:

1. Extended context length through condensed rotary position embeddings
2. Availability in both full fine-tuned and LoRA adapter variants
3. Optimization for structured tool use through fine-tuning
4. Integration with the broader ToolBench framework for efficient tool interaction

This architecture enables ToolLLaMA to effectively handle complex tool-use scenarios that require maintaining context across multiple tool calls, processing tool documentation, and generating appropriate API calls with parameters.

---

# Page: Data Collection and Preparation

# Data Collection and Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [preprocess/preprocess_retriever_data.py](preprocess/preprocess_retriever_data.py)
- [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv](toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv)

</details>



The ToolBench framework relies on high-quality data to train large language models with general tool-use capabilities. This page details the comprehensive process of collecting, annotating, and preparing the data that powers the ToolLLaMA models. The data collection pipeline captures real-world APIs, generates diverse instructions, and annotates them with solution paths using a novel depth-first search method.

For training infrastructure information, see [Training Infrastructure](#4).

## Overview of Data Collection Process

ToolBench's data collection process consists of three main stages:

1. **API Collection**: Gathering representational state transfer (REST) APIs from RapidAPI
2. **Instruction Generation**: Creating realistic instructions for both single-tool and multi-tool scenarios
3. **Answer Annotation**: Using a depth-first search based decision tree (DFSDT) approach to generate high-quality solution paths

This process has produced a dataset with impressive scale:
- 16,464 APIs from 3,451 tools
- 126,486 instruction-solution pairs
- 469,585 real API calls
- 4.0 average reasoning traces per solution

```mermaid
flowchart TD
    Start["Start"] --> APICollection["API Collection from RapidAPI"]
    APICollection --> InstructionGen["Instruction Generation"]
    InstructionGen --> SingleTool["Single-Tool Instructions (G1)"]
    InstructionGen --> IntraCatMulti["Intra-Category Multi-Tool (G2)"]
    InstructionGen --> IntraCollMulti["Intra-Collection Multi-Tool (G3)"]
    SingleTool --> AnswerAnnotation["Answer Annotation (DFSDT)"]
    IntraCatMulti --> AnswerAnnotation
    IntraCollMulti --> AnswerAnnotation
    AnswerAnnotation --> DataOrganization["Data Organization"]
    DataOrganization --> Preprocessing["Data Preprocessing"]
    Preprocessing --> FinalDataset["Final Training Dataset"]
```

Sources: [README.md:64-69](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## API Collection

The foundation of the ToolBench dataset is a comprehensive collection of REST APIs from RapidAPI, a platform hosting real-world APIs provided by developers. These APIs span across 49 different categories covering a wide range of functionalities.

### API Structure and Organization

APIs in ToolBench are organized hierarchically:

```mermaid
graph TD
    Collection["API Collection"] --> Categories["49 Categories"]
    Categories --> Tools["3,451 Tools"]
    Tools --> APIs["16,464 APIs"]
    
    subgraph "Example API Structure"
        ToolDoc["Tool JSON Documentation"] --> |contains| APIList["API List"]
        APIList --> |contains| API1["API 1: Endpoint + Parameters"]
        APIList --> |contains| API2["API 2: Endpoint + Parameters"]
        API1 --> |has| RequiredParams["Required Parameters"]
        API1 --> |has| OptionalParams["Optional Parameters"]
        API1 --> |has| ResponseExample["Response Example"]
    end
```

Each API is documented with:
- Name and description
- HTTP method (GET, POST, etc.)
- Required and optional parameters
- Example responses

Sources: [README.md:100-107](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## Instruction Generation

To create a diverse set of instructions, ToolBench uses a structured approach for generating three types of scenarios:

1. **Single-tool (G1)**: Instructions that require using a single API
2. **Intra-category multi-tool (G2)**: Instructions requiring multiple APIs from the same category
3. **Intra-collection multi-tool (G3)**: Instructions requiring multiple APIs from different categories

The instruction generation process leverages ChatGPT (GPT-3.5-turbo-16k) to create realistic queries based on API documentation.

```mermaid
flowchart TD
    APIDocumentation["API Documentation"] --> PromptGeneration["Prompt Generation"]
    PromptGeneration --> ChatGPT["ChatGPT (GPT-3.5-turbo-16k)"]
    ChatGPT --> RawInstructions["Raw Instructions"]
    RawInstructions --> Filtering["Quality Filtering"]
    Filtering --> FinalInstructions["Final Instructions"]
    
    subgraph "Instruction Types"
        G1["G1: Single-tool
        (e.g., 'Get weather in New York')"]
        G2["G2: Intra-category multi-tool
        (e.g., 'Compare weather in NY and LA')"]
        G3["G3: Intra-collection multi-tool
        (e.g., 'Plan a trip with weather and hotels')"]
    end
    
    FinalInstructions --> G1
    FinalInstructions --> G2
    FinalInstructions --> G3
```

Sources: [README.md:108-116](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## Answer Annotation with DFSDT

A key innovation in ToolBench is the Depth-First Search based Decision Tree (DFSDT) method for annotating instructions with high-quality solution paths. This approach significantly improves annotation efficiency compared to traditional Chain-of-Thought (CoT) or ReACT methods.

### DFSDT Process

The DFSDT approach explores multiple solution paths in a depth-first manner, building a decision tree where each node represents a state in the solution process:

```mermaid
flowchart TD
    Instruction["User Instruction"] --> RootNode["Root Node (Initial State)"]
    
    RootNode --> |"Think"| ThoughtNode1["Thought 1"]
    RootNode --> |"Think"| ThoughtNode2["Thought 2"]
    
    ThoughtNode1 --> |"Plan"| PlanNode1["Plan 1: Use API X"]
    ThoughtNode2 --> |"Plan"| PlanNode2["Plan 2: Use API Y"]
    
    PlanNode1 --> |"Execute"| APICall1["API Call X"]
    PlanNode2 --> |"Execute"| APICall2["API Call Y"]
    
    APICall1 --> |"Result"| Observation1["Observation 1"]
    APICall2 --> |"Result"| Observation2["Observation 2"]
    
    Observation1 --> |"Think"| NextThought1["Next Thought"]
    Observation2 --> |"Dead End"| Backtrack["Backtrack to Root"]
    
    NextThought1 --> |"Plan"| NextPlan["Plan: Use API Z"]
    NextPlan --> |"Execute"| FinalAPICall["API Call Z"]
    FinalAPICall --> |"Result"| FinalObservation["Final Observation"]
    FinalObservation --> |"Answer"| Solution["Solution Path"]
```

The annotated data includes:
- The complete solution path
- The model's reasoning process (thoughts)
- All API calls made
- The results of each API call
- The final answer derived from the solution

Sources: [README.md:109-116](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## Data Structure and Organization

The ToolBench dataset is organized into a structured directory hierarchy:

```mermaid
graph TD
    DataRoot["data/"] --> Instructions["instruction/"]
    DataRoot --> Answers["answer/"]
    DataRoot --> ToolEnv["toolenv/"]
    DataRoot --> Retrieval["retrieval/"]
    DataRoot --> TestInstructions["test_instruction/"]
    DataRoot --> TestQueryIDs["test_query_ids/"]
    DataRoot --> RetrievalTestIDs["retrieval_test_query_ids/"]
    DataRoot --> TrainingData["toolllama_G123_dfs_train.json"]
    DataRoot --> EvalData["toolllama_G123_dfs_eval.json"]
    
    Instructions --> G1Query["G1_query.json"]
    Instructions --> G2Query["G2_query.json"]
    Instructions --> G3Query["G3_query.json"]
    
    Answers --> G1Answer["G1_answer/"]
    Answers --> G2Answer["G2_answer/"]
    Answers --> G3Answer["G3_answer/"]
    
    ToolEnv --> Tools["tools/"]
    ToolEnv --> ResponseExamples["response_examples/"]
    
    Tools --> Categories["49 API Categories"]
```

Key components include:
- **instruction/**: Raw instruction data
- **answer/**: Solution path annotations
- **toolenv/**: API documentation, code, and example responses
- **retrieval/**: Data for training the API retriever
- **test_instruction/** and **test_query_ids/**: Test data for evaluation
- **toolllama_G123_dfs_train.json** and **toolllama_G123_dfs_eval.json**: Preprocessed data ready for model training

Sources: [README.md:121-146](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## Data Preprocessing for Training

Before training, the raw data undergoes several preprocessing steps to convert it into formats suitable for different components of the system.

### Preprocessing for Retrieval

For the tool retrieval component, data is processed to create document-query pairs:

```mermaid
flowchart TD
    RawData["Raw Data"] --> ReadQuery["Read Query File"]
    ReadQuery --> SplitData["Split Data into Train/Test"]
    SplitData --> ProcessData["Process Data into Pairs"]
    ProcessData --> CreateMappings["Create Doc/Query ID Mappings"]
    CreateMappings --> GenerateOutputs["Generate TSV/TXT Files"]
    
    GenerateOutputs --> CorpusTSV["corpus.tsv: API Documents"]
    GenerateOutputs --> TrainQuery["train.query.txt: Training Queries"]
    GenerateOutputs --> TestQuery["test.query.txt: Test Queries"]
    GenerateOutputs --> TrainQrels["qrels.train.tsv: Training Labels"]
    GenerateOutputs --> TestQrels["qrels.test.tsv: Test Labels"]
```

The preprocessing for retrieval creates:
- A corpus of API documents
- Training and test queries
- Relevance labels (qrels) for training the retriever

Sources: [preprocess/preprocess_retriever_data.py:1-110](https://github.com/OpenBMB/ToolBench/blob/master/preprocess/preprocess_retriever_data.py)

### Preprocessing for ToolLLaMA

For training the ToolLLaMA models, data is preprocessed into a format suitable for supervised fine-tuning:

```mermaid
flowchart TD
    ToolData["Tool Data Directory"] --> ReadAnswers["Read Answer Files"]
    ReadAnswers --> ApplyMethod["Apply DFS Method"]
    ApplyMethod --> FormatConversations["Format as Conversations"]
    FormatConversations --> SplitDatasets["Split into Train/Eval/Test"]
    SplitDatasets --> CombineData["Combine G1/G2/G3 Data"]
    CombineData --> FinalTrainingFile["toolllama_G123_dfs_train.json"]
    CombineData --> FinalEvalFile["toolllama_G123_dfs_eval.json"]
```

The preprocessing for ToolLLaMA converts the raw solution paths into a conversation format that includes:
- User query
- Tool thoughts (reasoning process)
- Tool calls and their results
- Final answer

Sources: [README.md:196-205](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## Data Quality and Statistics

The ToolBench dataset has impressive scale and quality metrics:

| Category | Metric | Value |
|----------|--------|-------|
| Tools | Number of tools | 3,451 |
| APIs | Number of APIs | 16,464 |
| Instances | Dataset size | 126,486 |
| API Calls | Total API calls | 469,585 |
| Reasoning | Average reasoning traces | 4.0 |

The distribution across different instruction types ensures comprehensive coverage:
- G1 (Single-tool): Instructions for individual API usage
- G2 (Intra-category): Instructions requiring multiple APIs from the same category
- G3 (Intra-collection): Instructions requiring multiple APIs from different categories

This diverse distribution helps train models that can handle a wide range of tool-use scenarios, from simple single-tool tasks to complex multi-tool reasoning.

Sources: [README.md:7-11](https://github.com/OpenBMB/ToolBench/blob/master/README.md), [README.md:97-99](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

## Conclusion

The data collection and preparation process in ToolBench is a crucial foundation for training powerful tool-using language models. By systematically collecting real-world APIs, generating diverse instructions, and annotating them with high-quality solution paths using the DFSDT method, ToolBench provides a comprehensive dataset for developing and evaluating tool-augmented language models.

This data has enabled the creation of ToolLLaMA models that demonstrate impressive performance in tool-use tasks, achieving results comparable to models like ChatGPT on various benchmarks, as shown by the evaluation results.

Sources: [README.md:626-652](https://github.com/OpenBMB/ToolBench/blob/master/README.md)

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds_configs/stage2.json](ds_configs/stage2.json)
- [ds_configs/stage3.json](ds_configs/stage3.json)
- [scripts/train_toolllama.sh](scripts/train_toolllama.sh)
- [scripts/train_toolllama_lora.sh](scripts/train_toolllama_lora.sh)
- [toolbench/train/train.py](toolbench/train/train.py)
- [toolbench/train/train_lora.py](toolbench/train/train_lora.py)

</details>



This page documents the training infrastructure for ToolLLaMA models in the ToolBench project. It covers the architecture, data processing pipeline, and training methods employed to develop tool-augmented language models.

For details on model architecture, see [ToolLLaMA Models](#2) and [Model Architecture](#2.1). For information about data preparation, see [Data Collection and Preparation](#3).

## System Overview

The training infrastructure in ToolBench provides a flexible framework for fine-tuning large language models with tool-use capabilities. It supports both full parameter fine-tuning and parameter-efficient approaches like LoRA (Low-Rank Adaptation).

```mermaid
flowchart TD
    subgraph "Training Infrastructure"
        direction TB
        Input["Input Data JSON"] --> DataLoading["Data Loading & Processing"]
        DataLoading --> TokenizedData["Tokenized Conversations"]
        TokenizedData --> |"Format for Training"| TrainingLoop["Training Loop"]
        
        subgraph "Model Initialization"
            BaseModel["Base LLaMA Model"] --> |"Optional: Context Extension"| ExtendedModel["Extended Context Model"]
            ExtendedModel --> |"Full Fine-tuning"| FullFT["Full Parameter Training"]
            ExtendedModel --> |"LoRA"| LoRAFT["Parameter-Efficient Training"]
        end
        
        ModelInit["Model Initialization"] --> TrainingLoop
        
        TrainingLoop --> |"DeepSpeed/FSDP"| DistTraining["Distributed Training"]
        DistTraining --> SavedModel["Trained ToolLLaMA Model"]
    end
```

Sources: [toolbench/train/train.py](), [toolbench/train/train_lora.py]()

## Data Processing Pipeline

The training infrastructure uses a sophisticated data processing pipeline that handles conversation-based training data, applying appropriate templates and tokenization for model consumption.

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        direction LR
        RawData["JSON Training Data"] --> |"make_supervised_data_module()"| DataModule["Supervised Data Module"]
        
        DataModule --> |"Eager Loading"| SupervisedDS["SupervisedDataset"]
        DataModule --> |"Lazy Loading"| LazyDS["LazySupervisedDataset"]
        
        SupervisedDS --> |"preprocess()"| TokenizedBatch["Tokenized Batches"]
        LazyDS --> |"preprocess() on-demand"| TokenizedBatch
        
        subgraph "Preprocessing Details"
            direction TB
            Conv["Conversation Template"] --> |"Apply Template"| Formatted["Formatted Dialogues"]
            Formatted --> |"Tokenize"| InputIDs["input_ids"]
            InputIDs --> |"Mask for LLM Output"| Labels["labels"]
            InputIDs --> |"Non-padding Tokens"| AttentionMask["attention_mask"]
        end
    end
```

Sources: [toolbench/train/train.py:90-222](), [toolbench/train/train.py:225-248]()

## Training Methods

The infrastructure supports two primary training methods, each with its own advantages.

### Full Fine-tuning

Full fine-tuning updates all parameters of the language model. This approach offers maximum performance but requires significant computational resources.

```mermaid
flowchart TD
    subgraph "Full Fine-tuning Process"
        direction TB
        Data["Training Data"] --> Trainer["Trainer"]
        BaseModel["Base LLaMA Model"] --> |"Load & Initialize"| FullModel["Full Parameter Model"]
        FullModel --> Trainer
        Trainer --> |"Update All Parameters"| TrainedModel["Trained ToolLLaMA"]
        
        subgraph "Training Configuration"
            direction LR
            FSDP["FSDP Sharding"] --- GradCheck["Gradient Checkpointing"]
            GradCheck --- SeqExpand["Sequence Length Expansion"]
        end
    end
```

Sources: [toolbench/train/train.py:251-295](), [scripts/train_toolllama.sh]()

### LoRA Fine-tuning

LoRA (Low-Rank Adaptation) is a parameter-efficient fine-tuning method that updates only a small subset of adapter parameters while keeping the base model frozen.

```mermaid
flowchart TD
    subgraph "LoRA Fine-tuning Process"
        direction TB
        Data["Training Data"] --> Trainer["Trainer"]
        BaseModel["Base LLaMA Model"] --> |"Load & Initialize"| FrozenModel["Frozen Base Parameters"]
        
        subgraph "LoRA Configuration"
            direction LR
            LoRAR["LoRA Rank (r=8)"] --- LoRAAlpha["LoRA Alpha (16)"]
            LoRAAlpha --- TargetModules["Target Modules (q_proj, v_proj)"]
            TargetModules --- LoRADropout["LoRA Dropout (0.05)"]
        end
        
        FrozenModel --> |"Add LoRA Adapters"| AdapterModel["Model with LoRA Adapters"]
        AdapterModel --> Trainer
        Trainer --> |"Update Only LoRA Parameters"| TrainedModel["ToolLLaMA-LoRA"]
    end
```

Sources: [toolbench/train/train_lora.py:43-51](), [toolbench/train/train_lora.py:115-123](), [scripts/train_toolllama_lora.sh]()

## Distributed Training Architecture

The training infrastructure leverages advanced distributed training techniques to handle large language models efficiently.

```mermaid
flowchart TD
    subgraph "Distributed Training Architecture"
        direction TB
        DataParallel["Data Parallelism"] --> FSDP["Fully Sharded Data Parallel"]
        DataParallel --> DeepSpeed["DeepSpeed"]
        
        DeepSpeed --> ZeRO2["ZeRO Stage 2"]
        DeepSpeed --> ZeRO3["ZeRO Stage 3"]
        
        subgraph "ZeRO Optimization"
            direction LR
            ShardOptim["Optimizer State Sharding"] --- GradientSharding["Gradient Sharding"]
            GradientSharding --- ParamSharding["Parameter Sharding (Stage 3)"]
            ParamSharding --- CPUOffload["CPU Offloading"]
        end
        
        FSDP --> |"Used for Full FT"| FullFT["Full Fine-tuning"]
        ZeRO2 --> |"Used for LoRA"| LoRAFT["LoRA Fine-tuning"]
        ZeRO3 --> |"Alternative for Large Models"| LargeScale["Large-scale Training"]
    end
```

Sources: [scripts/train_toolllama.sh:24-25](), [scripts/train_toolllama_lora.sh:26](), [ds_configs/stage2.json:30-42](), [ds_configs/stage3.json:30-48]()

## Training Configurations

### Common Parameters

The training infrastructure uses dataclasses to define configurations for model, data, and training.

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| Model Arguments | `model_name_or_path` | Path to pretrained model |
| Data Arguments | `data_path`, `eval_data_path`, `conv_template`, `lazy_preprocess` | Data loading configuration |
| Training Arguments | `source_model_max_length`, `model_max_length`, `output_dir`, `learning_rate` | Training process configuration |
| LoRA Arguments | `lora_r`, `lora_alpha`, `lora_target_modules`, `lora_dropout` | LoRA-specific configuration |

Sources: [toolbench/train/train.py:36-70](), [toolbench/train/train_lora.py:43-52]()

### Context Length Extension

The infrastructure includes a special feature for extending the context length of the base model, allowing ToolLLaMA to handle longer sequences.

```mermaid
flowchart LR
    subgraph "Context Length Extension"
        direction TB
        BaseModel["Base LLaMA (2048 tokens)"] --> |"replace_llama_with_condense()"| ExtendedModel["Extended LLaMA (8192 tokens)"]
        
        subgraph "Implementation Details"
            direction LR
            CondenseRatio["Condense Ratio (4x)"] --- PositionalEmbedding["Modified Positional Embedding"]
            PositionalEmbedding --- AttentionMechanism["Adapted Attention Mechanism"]
        end
    end
```

Sources: [toolbench/train/train.py:258-261](), [toolbench/train/train_lora.py:102-105](), [scripts/train_toolllama.sh:27-28](), [scripts/train_toolllama_lora.sh:22-23]()

## Training Scripts

The repository provides convenient scripts for launching training jobs with pre-configured settings.

### Full Fine-tuning Script

```bash
# Using FSDP (Fully Sharded Data Parallel)
torchrun --nproc_per_node=2 --master_port=20001 toolbench/train/train.py \
    --model_name_or_path huggyllama/llama-7b \
    --data_path data/toolllama_G123_dfs_train.json \
    --conv_template tool-llama-single-round \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer' \
    --source_model_max_length 2048 \
    --model_max_length 8192
```

Sources: [scripts/train_toolllama.sh]()

### LoRA Fine-tuning Script

```bash
# Using DeepSpeed ZeRO Stage 2
deepspeed --master_port=20001 toolbench/train/train_lora.py \
    --model_name_or_path huggyllama/llama-7b \
    --data_path data/toolllama_G123_dfs_train.json \
    --conv_template tool-llama-single-round \
    --deepspeed ds_configs/stage2.json \
    --source_model_max_length 2048 \
    --model_max_length 8192
```

Sources: [scripts/train_toolllama_lora.sh]()

## Training Workflow Integration

The training infrastructure integrates with the broader ToolBench ecosystem, connecting with data collection and evaluation components.

```mermaid
flowchart TD
    subgraph "Training Workflow Integration"
        direction TB
        DataCollection["Data Collection"] --> |"Processed Training Data"| TrainingInfra["Training Infrastructure"]
        TrainingInfra --> |"Fine-tuned Models"| ModelVariants["ToolLLaMA Variants"]
        ModelVariants --> |"Performance Assessment"| ToolEval["ToolEval System"]
        
        subgraph "Training Infrastructure Components"
            direction LR
            DataProcessing["Data Processing"] --- ModelTraining["Model Training"]
            ModelTraining --- DistributedExecution["Distributed Execution"]
            DistributedExecution --- CheckpointManagement["Checkpoint Management"]
        end
        
        subgraph "Model Variants Output"
            direction LR
            ToolLLaMA7B["ToolLLaMA-7B"] --- ToolLLaMALoRA["ToolLLaMA-LoRA"]
        end
    end
```

Sources: [toolbench/train/train.py](), [toolbench/train/train_lora.py]()

## Technical Implementation Details

### Dataset Classes

The training infrastructure uses two main dataset classes:

1. **SupervisedDataset**: Processes all data at initialization
2. **LazySupervisedDataset**: Processes data on-demand during training

Both implement the PyTorch Dataset interface and are responsible for:
- Applying conversation templates to structure the dialogues
- Tokenizing the conversations
- Generating appropriate labels for training
- Masking the input so the model is only trained on assistant outputs

Sources: [toolbench/train/train.py:169-222]()

### Token Masking Strategy

A key aspect of the training process is the masking strategy that ensures the model is only trained to predict the assistant's responses, not the user inputs or system prompts.

```mermaid
flowchart LR
    subgraph "Token Masking Strategy"
        direction TB
        Input["Full Conversation"] --> |"Tokenize"| TokenizedInput["Tokenized Sequence"]
        TokenizedInput --> |"Create Target Copy"| TargetSeq["Target Sequence"]
        TargetSeq --> |"Mask Non-Assistant Tokens"| MaskedTarget["Masked Target"]
        
        subgraph "Masking Logic"
            direction LR
            FindSep["Find Separator Tokens"] --> SplitTurns["Split Into Turns"]
            SplitTurns --> IdentifyPrefix["Identify Instruction Prefix"] 
            IdentifyPrefix --> ApplyMask["Apply IGNORE_TOKEN_ID"]
        end
    end
```

Sources: [toolbench/train/train.py:119-161]()

## Hardware Requirements

The training infrastructure is designed to work with varying hardware setups:

| Training Method | Minimum GPU Memory | Optimal Configuration | Training Time (Approximate) |
|-----------------|-------------------|----------------------|----------------------------|
| Full Fine-tuning | 2× A100 80GB | 8× A100 80GB | 1-2 days (2 epochs) |
| LoRA Fine-tuning | 1× A100 40GB | 4× A100 40GB | 12-24 hours (5 epochs) |

Sources: [scripts/train_toolllama.sh:2](), [scripts/train_toolllama_lora.sh]()

---

# Page: Full Fine-tuning

# Full Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/train_toolllama.sh](scripts/train_toolllama.sh)
- [scripts/train_toolllama_lora.sh](scripts/train_toolllama_lora.sh)
- [toolbench/train/train.py](toolbench/train/train.py)
- [toolbench/train/train_lora.py](toolbench/train/train_lora.py)

</details>



## Purpose and Scope

This page documents the full fine-tuning process for ToolLLaMA models in the ToolBench framework. Full fine-tuning refers to the process of updating all parameters of a pre-trained language model on a specific dataset, as opposed to parameter-efficient methods like LoRA (for information about LoRA fine-tuning, see [LoRA Fine-tuning](#4.2)). This document covers the data preparation, training infrastructure, configuration options, and execution process for full fine-tuning ToolLLaMA models.

## Overview of Full Fine-tuning in ToolBench

Full fine-tuning in ToolBench adapts pre-trained LLaMA models to become proficient at using tools through APIs. The process updates all model parameters using supervised fine-tuning on tool-use conversations, enhancing the model's ability to understand and execute tool-based tasks.

```mermaid
flowchart TD
    subgraph "Full Fine-tuning Process"
        direction TB
        A["Pre-trained LLaMA Model"] --> B["Data Preparation"]
        B --> C["Context Length Extension"]
        C --> D["Full Parameter Update"]
        D --> E["ToolLLaMA Model"]
    end
    
    subgraph "Key Components"
        direction TB
        F["SupervisedDataset"] --> G["Trainer"]
        H["FSDP Sharding"] --> G
        I["Context Extension"] --> G
    end
    
    C -.-> I
    D -.-> G
    B -.-> F
```

Sources: [toolbench/train/train.py:251-295](), [scripts/train_toolllama.sh:1-31]()

## Training Infrastructure Components

### Main Classes and Functions

The full fine-tuning process is primarily implemented in `train.py` with these key components:

1. **Data Classes**:
   - `ModelArguments`: Configuration for model paths
   - `DataArguments`: Configuration for dataset paths and preprocessing
   - `TrainingArguments`: Configuration for training hyperparameters

2. **Dataset Classes**:
   - `SupervisedDataset`: Standard data loading
   - `LazySupervisedDataset`: Memory-efficient loading for large datasets

3. **Utility Functions**:
   - `preprocess()`: Converts raw conversations to tokenized model inputs
   - `make_supervised_data_module()`: Prepares train/test datasets
   - `safe_save_model_for_hf_trainer()`: Efficiently saves model checkpoints

```mermaid
classDiagram
    class ModelArguments {
        +model_name_or_path: str
    }
    
    class DataArguments {
        +data_path: str
        +eval_data_path: str
        +conv_template: str
        +lazy_preprocess: bool
    }
    
    class TrainingArguments {
        +cache_dir: str
        +source_model_max_length: int
        +model_max_length: int
        +other training params...
    }
    
    class SupervisedDataset {
        +input_ids: tensor
        +labels: tensor
        +attention_mask: tensor
        +__getitem__()
        +__len__()
    }
    
    class LazySupervisedDataset {
        +tokenizer
        +raw_data
        +cached_data_dict
        +__getitem__()
        +__len__()
    }
    
    DataArguments --> SupervisedDataset: configures
    DataArguments --> LazySupervisedDataset: configures
    TrainingArguments --> Trainer: configures
    ModelArguments --> "AutoModelForCausalLM": loads
```

Sources: [toolbench/train/train.py:36-69](), [toolbench/train/train.py:169-222]()

## Data Preparation and Processing

Before training, conversations are processed into a format suitable for the model:

1. Raw data is loaded from JSON files
2. Conversations are formatted according to the chosen template (e.g., "tool-llama-single-round")
3. Data is tokenized and masks are applied to focus loss computation on assistant outputs only

```mermaid
flowchart TD
    A["JSON Data"] --> B["Formatting with\nConversation Template"]
    B --> C["Tokenization"]
    C --> D["Loss Mask Creation"]
    D --> E["Ready for Training"]
    
    subgraph "Mask Creation Process"
        F["Original Tokens"] --> G["Mask User Inputs"]
        G --> H["Only Train on\nAssistant Outputs"]
    end
```

Sources: [toolbench/train/train.py:90-166](), [toolbench/train/train.py:225-248]()

The preprocessing function `preprocess()` handles several important tasks:
- Applies conversation templates for proper formatting
- Tokenizes conversations with appropriate padding/truncation
- Creates attention masks
- Creates label masks that focus training loss on the assistant's responses only

## Context Length Extension

ToolBench implements a context length extension technique that allows the model to handle sequences up to 8192 tokens (4x the original 2048 token limit of LLaMA):

```mermaid
flowchart LR
    A["Original LLaMA\nModel (2048 tokens)"] --> B["replace_llama_with_condense()"]
    B --> C["Modified Model\nwith 8192 token support"]
    
    subgraph "Context Extension"
        D["Modified Attention\nMechanism"] --> E["Extended Position\nEmbeddings"]
        E --> F["Condense Ratio = 4"]
    end
```

Sources: [toolbench/train/train.py:258-261](), [scripts/train_toolllama.sh:27-28]()

## Training Configuration and Execution

The training process is configured through a shell script that sets numerous hyperparameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Model | huggyllama/llama-7b | Base pre-trained model |
| Conversation template | tool-llama-single-round | Formatting style for conversations |
| Training epochs | 2 | Number of complete passes through the data |
| Batch size | 2 per device | Samples processed in parallel |
| Gradient accumulation | 8 steps | Effective batch size = 2×2×8 = 32 |
| Learning rate | 5e-5 | Step size for optimizer |
| Parallelization | FSDP | Fully Sharded Data Parallel for memory efficiency |
| Context length | 8192 (from 2048) | Maximum sequence length |

Sources: [scripts/train_toolllama.sh:4-31]()

## Distributed Training with FSDP

ToolBench uses Fully Sharded Data Parallel (FSDP) for efficient distributed training, which is essential for full fine-tuning as it requires significant GPU memory:

```mermaid
flowchart TD
    A["torchrun"] --> B["Multi-GPU\nDistributed Training"]
    B --> C["FSDP Sharding"]
    C --> D["LlamaDecoderLayer\nWrapping"]
    
    subgraph "Memory Efficiency Techniques"
        E["Parameter Sharding"] --> F["Gradient Checkpointing"]
        F --> G["Mixed Precision (BF16)"]
    end
```

Sources: [scripts/train_toolllama.sh:4-26]()

## Full Fine-tuning vs. LoRA

Full fine-tuning differs significantly from LoRA fine-tuning in several aspects:

| Aspect | Full Fine-tuning | LoRA Fine-tuning |
|--------|------------------|------------------|
| Parameters updated | All model parameters | Only low-rank adaptation matrices |
| Memory requirements | Higher (uses FSDP) | Lower |
| Training script | train.py | train_lora.py |
| Performance | Generally better | Slightly lower but efficient |
| Disk space | Full model size (~13GB for 7B) | Base model + small adapter (~100MB) |
| Distributed training | FSDP with transformer layer wrapping | DeepSpeed ZeRO |

Sources: [toolbench/train/train.py:251-295](), [toolbench/train/train_lora.py:91-166]()

## Training Process Execution

The full fine-tuning process follows these steps:

1. Parse command-line arguments for model, data, and training configurations
2. Apply context length extension if needed
3. Initialize tokenizer with appropriate settings
4. Prepare the training and evaluation datasets
5. Initialize the model with distributed training setup
6. Create the Trainer with appropriate configurations
7. Execute training (resuming from checkpoint if available)
8. Save the fine-tuned model

```mermaid
flowchart TD
    A["Parse Arguments"] --> B["Setup Context Extension"]
    B --> C["Initialize Tokenizer"]
    C --> D["Prepare Datasets"]
    D --> E["Initialize Model"]
    E --> F["Configure Trainer"]
    F --> G{"Resume Training?"}
    G -- "Yes" --> H["Resume from Checkpoint"]
    G -- "No" --> I["Start New Training"]
    H --> J["Save Model"]
    I --> J
```

Sources: [toolbench/train/train.py:251-291]()

## Running Full Fine-tuning

To execute full fine-tuning on your own infrastructure, use the provided script:

```bash
export PYTHONPATH=./
export CUDA_VISIBLE_DEVICES=0,1  # Specify GPUs to use

torchrun --nproc_per_node=2 --master_port=20001 toolbench/train/train.py \
    --model_name_or_path huggyllama/llama-7b \
    --data_path data/toolllama_G123_dfs_train.json \
    --eval_data_path data/toolllama_G123_dfs_eval.json \
    --conv_template tool-llama-single-round \
    # Additional parameters...
```

Sources: [scripts/train_toolllama.sh:1-31]()

## Best Practices and Recommendations

When performing full fine-tuning of ToolLLaMA models:

1. **Hardware Requirements**: Full fine-tuning of 7B models requires at least 2x A100 (80GB) or equivalent GPUs
2. **Data Quality**: Ensure high-quality, diverse tool-use examples in your training data
3. **Checkpointing**: Use the save_strategy="epoch" to maintain checkpoints in case training is interrupted
4. **Warmup**: A warmup ratio of 0.03-0.05 helps stabilize early training
5. **Monitoring**: Watch for signs of overfitting by comparing training and validation losses

Sources: [scripts/train_toolllama.sh:15-20](), [toolbench/train/train.py:251-295]()

---

# Page: LoRA Fine-tuning

# LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/train_toolllama.sh](scripts/train_toolllama.sh)
- [scripts/train_toolllama_lora.sh](scripts/train_toolllama_lora.sh)
- [toolbench/train/train.py](toolbench/train/train.py)
- [toolbench/train/train_lora.py](toolbench/train/train_lora.py)

</details>



## Purpose and Overview

This document explains the Parameter-Efficient Fine-Tuning (PEFT) approach using Low-Rank Adaptation (LoRA) in the ToolBench framework. LoRA fine-tuning allows efficient adaptation of large language models for tool manipulation tasks with minimal computational resources compared to full fine-tuning (covered in [Full Fine-tuning](#4.1)).

ToolBench implements LoRA fine-tuning for the ToolLLaMA model, enabling the training of tool-augmented language models with significantly fewer trainable parameters while maintaining performance.

Sources: [toolbench/train/train_lora.py](), [scripts/train_toolllama_lora.sh]()

## LoRA: Technical Background

LoRA (Low-Rank Adaptation) is a parameter-efficient fine-tuning technique that:

1. Freezes the pre-trained model weights
2. Injects trainable low-rank decomposition matrices into transformer layers
3. Reduces the number of trainable parameters by 99+% compared to full fine-tuning

The key insight is that adapting LLMs to downstream tasks often requires changes that can be captured in a low-dimensional subspace.

```mermaid
graph TD
    subgraph "LoRA Architecture"
        input["Input"] --> frozen["Frozen Pretrained Weights"]
        input --> lora_path["LoRA Adapter Path"]
        
        lora_path --> lowrank_down["Low-Rank Down Projection (r×d)"]
        lowrank_down --> lowrank_up["Low-Rank Up Projection (d×r)"]
        lowrank_up --> scale["Scale by α/r"]
        
        frozen --> addition["+ Addition"]
        scale --> addition
        addition --> output["Output"]
    end
```

Sources: [toolbench/train/train_lora.py:43-52]()

## LoRA Implementation in ToolBench

ToolBench implements LoRA through the `peft` library, configuring adapters for specific modules in the LLaMA model.

```mermaid
graph TD
    subgraph "ToolBench LoRA Implementation Flow"
        pretrained["Pretrained LLaMA Model"] --> model_load["AutoModelForCausalLM.from_pretrained()"]
        model_load --> lora_config["Create LoraConfig"]
        lora_config --> peft_model["Apply get_peft_model()"]
        peft_model --> training["Train with Trainer"]
        training --> save["Save LoRA Weights Only"]
    end
```

The main components involved in LoRA fine-tuning include:

1. **LoraArguments**: Dataclass defining LoRA-specific parameters
2. **DeepSpeed Integration**: For distributed training and memory optimization
3. **Custom State Dict Management**: For proper saving of LoRA weights with DeepSpeed

Sources: [toolbench/train/train_lora.py:43-52](), [toolbench/train/train_lora.py:115-123]()

## LoRA Configuration Parameters

The `LoraArguments` dataclass specifies the key parameters for LoRA fine-tuning:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `lora_r` | 8 | Rank of the low-rank decomposition matrices |
| `lora_alpha` | 16 | Scaling factor for LoRA (higher = stronger adaptation) |
| `lora_dropout` | 0.05 | Dropout probability for the LoRA layers |
| `lora_target_modules` | ["q_proj", "v_proj"] | Which modules to apply LoRA to |
| `lora_weight_path` | "" | Path to load pre-trained LoRA weights (if any) |
| `lora_bias` | "none" | How to handle bias parameters ("none", "all", or "lora_only") |

These parameters control the tradeoff between adaptation capacity and computational efficiency.

Sources: [toolbench/train/train_lora.py:43-52]()

## Training Process

### Implementation Details

The implementation follows these key steps:

1. Load the pre-trained LLaMA model
2. Apply LoRA configuration to target modules (default: query and value projections)
3. Enable input gradient computation if using gradient checkpointing
4. Set up tokenizer and data module
5. Initialize and run the trainer
6. Save only the LoRA state dictionary

The script handles DeepSpeed's ZeRO-3 optimization strategy by gathering parameters before saving.

```mermaid
sequenceDiagram
    participant Script as "train_lora.py"
    participant Model as "LLaMA Model"
    participant PEFT as "PEFT Library"
    participant Trainer as "HF Trainer"
    participant DeepSpeed as "DeepSpeed"
    
    Script->>Model: Load pretrained model
    Script->>PEFT: Create LoraConfig
    PEFT->>Model: Apply get_peft_model
    Script->>Model: Enable input_require_grads if gradient_checkpointing
    Script->>Trainer: Initialize with model
    Script->>DeepSpeed: Configure distributed training
    Trainer->>Model: Train for specified epochs
    Script->>Model: Extract LoRA state_dict (maybe_zero_3)
    Script->>Model: Save LoRA weights only
```

Sources: [toolbench/train/train_lora.py:91-164]()

### Script Configuration

ToolBench provides a ready-to-use script for LoRA fine-tuning with specific configurations:

```bash
# Example usage from train_toolllama_lora.sh
deepspeed --master_port=20001 toolbench/train/train_lora.py \
    --model_name_or_path huggyllama/llama-7b \
    --data_path data/toolllama_G123_dfs_train.json \
    --eval_data_path data/toolllama_G123_dfs_eval.json \
    --conv_template tool-llama-single-round \
    --output_dir toolllama_lora
```

Key training configuration parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `model_name_or_path` | huggyllama/llama-7b | Base model to fine-tune |
| `data_path` | data/toolllama_G123_dfs_train.json | Training data |
| `eval_data_path` | data/toolllama_G123_dfs_eval.json | Evaluation data |
| `conv_template` | tool-llama-single-round | Conversation format |
| `per_device_train_batch_size` | 4 | Batch size per GPU for training |
| `gradient_accumulation_steps` | 2 | Number of updates before backward pass |
| `learning_rate` | 5e-5 | Learning rate for training |
| `num_train_epochs` | 5 | Number of training epochs |
| `source_model_max_length` | 2048 | Original context length |
| `model_max_length` | 8192 | Extended context length |
| `deepspeed` | ds_configs/stage2.json | DeepSpeed configuration |

Sources: [scripts/train_toolllama_lora.sh:1-27]()

## Context Length Extension

ToolBench's LoRA fine-tuning supports context length extension from 2048 to 8192 tokens, using a position interpolation technique:

```mermaid
graph LR
    subgraph "Context Length Extension"
        orig["Original Position Embeddings (2048)"] --> interpolate["Position Interpolation"]
        interpolate --> extended["Extended Position Embeddings (8192)"]
    end
```

This extension is implemented via the `replace_llama_with_condense` function, which is called if the source and target lengths differ.

Sources: [toolbench/train/train_lora.py:102-105]()

## Memory Optimization Techniques

ToolBench employs several memory optimization techniques for LoRA fine-tuning:

1. **DeepSpeed Integration**: Uses ZeRO optimizer stages for distributed training
2. **Gradient Checkpointing**: Trades computation for memory by not storing intermediate activations
3. **FlashAttention**: Uses a more memory-efficient attention implementation
4. **LoRA itself**: Drastically reduces the number of trainable parameters

These optimizations enable fine-tuning on consumer-grade hardware or with larger batch sizes on high-end hardware.

Sources: [toolbench/train/train_lora.py:127-134](), [toolbench/train/train_lora.py:36-40]()

## Comparison with Full Fine-tuning

| Aspect | LoRA Fine-tuning | Full Fine-tuning |
|--------|------------------|------------------|
| **Script** | train_lora.py | train.py |
| **Trainable Parameters** | ~0.1-1% of model | 100% of model |
| **GPU Memory** | Much lower | Much higher |
| **Training Speed** | Faster | Slower |
| **Disk Usage** | ~10-100 MB | ~13 GB (for 7B model) |
| **Performance** | Comparable to full fine-tuning | Slightly better |
| **Deployment** | Requires base model + LoRA weights | Single model |

Sources: [toolbench/train/train_lora.py](), [toolbench/train/train.py]()

## Integration with Training Pipeline

ToolBench's LoRA fine-tuning leverages the same data processing infrastructure as full fine-tuning, including:

1. Loading and preprocessing conversation data
2. Applying templates for tool interactions
3. Creating train/validation splits
4. Tokenizing with appropriate padding and truncation

The key difference is in how the model is initialized and which parameters are updated during training.

Sources: [toolbench/train/train_lora.py:145](), [toolbench/train/train.py:225-248]()

## Using a LoRA-fine-tuned Model

After training, the LoRA weights are saved separately and can be applied to a base model for inference:

```mermaid
graph TD
    subgraph "Inference with LoRA Model"
        base["Base LLaMA Model"] --> load_base["Load Base Model"]
        lora["LoRA Weights"] --> load_lora["Load LoRA Adapter"]
        load_base --> merge["Apply Adapter to Model"]
        load_lora --> merge
        merge --> inference["Run Inference"]
    end
```

To use a LoRA-fine-tuned model in the ToolBench inference pipeline, you need to:

1. Load the base model
2. Apply the LoRA weights using the PEFT library
3. Use the model in the standard inference pipeline

This modular approach allows for efficient storage and deployment of multiple fine-tuned models sharing the same base model weights.

Sources: [toolbench/train/train_lora.py:159-163]()

---

# Page: Inference Pipeline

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

# Page: Single-Tool and Multi-Tool Inference

# Single-Tool and Multi-Tool Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [toolbench/inference/Downstream_tasks/rapidapi.py](toolbench/inference/Downstream_tasks/rapidapi.py)
- [toolbench/inference/qa_pipeline.py](toolbench/inference/qa_pipeline.py)
- [toolbench/inference/server.py](toolbench/inference/server.py)
- [toolbench/model/model_adapter.py](toolbench/model/model_adapter.py)

</details>



This document explains how ToolBench processes queries using one or multiple tools during inference. It covers both single-tool and multi-tool inference mechanisms, the associated algorithms, and how tool execution is handled within the inference pipeline. For information about open-domain inference with tool retrieval, see [Open-Domain Inference](#5.2).

## Overview

ToolBench supports two primary inference modes:

1. **Single-Tool Inference**: Uses a single tool with a linear reasoning path (Chain of Thought)
2. **Multi-Tool Inference**: Combines multiple tools with a tree-based exploration approach (DFS)

Both modes are implemented within the same inference pipeline but use different algorithms to handle tool-augmented reasoning.

```mermaid
flowchart TD
    subgraph "Inference Modes"
        Query[/"User Query"/] --> InferenceSystem["QA Pipeline"]
        InferenceSystem --> SingleToolMode["Single-Tool Mode (CoT@1)"]
        InferenceSystem --> MultiToolMode["Multi-Tool Mode (DFS)"]
        
        SingleToolMode --> |"sequential reasoning"| SinglePath["Linear Tool Execution Path"]
        MultiToolMode --> |"tree exploration"| MultiPath["Multiple Tool Execution Paths"]
        
        SinglePath --> SingleAnswer["Final Answer"]
        MultiPath --> MultiAnswer["Final Answer"]
    end
```

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:456-478]()

## Tool Representation

Before diving into the inference algorithms, it's important to understand how tools are represented in the system.

### Tool Definition Format

Tools in ToolBench are primarily RapidAPI endpoints converted to a function-calling format. Each tool has:

```mermaid
classDiagram
    class Tool {
        name: string
        description: string
        parameters: object
    }
    
    class Parameters {
        type: "object"
        properties: map~string, Parameter~
        required: string[]
        optional: string[]
    }
    
    class Parameter {
        type: string
        description: string
        example_value: any
    }
    
    Tool *-- Parameters
    Parameters *-- Parameter
```

The system converts RapidAPI JSON definitions to this format using the `api_json_to_openai_json` method in the `rapidapi_wrapper` class.

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:185-266]()

## Inference Pipeline Components

The inference pipeline consists of several key components that work together to process queries using tools.

```mermaid
flowchart TD
    subgraph "Inference Pipeline Components"
        Query[/"User Query"/] --> Runner["pipeline_runner"]
        Runner --> |"initializes"| Environment["rapidapi_wrapper"]
        Runner --> |"loads"| Model["ToolLLaMA Model"]
        Runner --> |"selects"| Algorithm["Inference Algorithm"]
        
        Environment --> |"defines"| Tools["Tool Functions"]
        Environment --> |"executes"| ToolCalls["Tool API Calls"]
        
        Algorithm --> |"CoT@1"| SingleChain["single_chain"]
        Algorithm --> |"DFS"| DFSSearch["DFS_tree_search"]
        
        Model --> |"generates"| Actions["Tool Actions"]
        ToolCalls --> |"returns"| Observations["Observations"]
        
        Actions --> ToolCalls
        Observations --> Model
    end
```

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:391-412](), [toolbench/inference/Downstream_tasks/rapidapi.py:55-113]()

## Single-Tool Inference

Single-tool inference uses the Chain of Thought (CoT) algorithm, which follows a linear reasoning process.

### CoT Algorithm

When running with the `CoT@1` method, the system:

1. Provides the model with a query and a single tool description
2. The model generates a reasoning step and a tool call
3. The tool is executed, and the result is provided to the model
4. The model continues reasoning based on the observation
5. Steps repeat until the model calls the "Finish" function with a final answer

```mermaid
sequenceDiagram
    participant User
    participant Model as ToolLLaMA
    participant Environment as rapidapi_wrapper
    participant API as RapidAPI Service
    
    User->>Model: Query
    Note over Model: Consider available tool
    
    Model->>Environment: Tool call with parameters
    Environment->>API: Execute API call
    API->>Environment: Return API response
    Environment->>Model: Processed observation
    
    Note over Model: Reasoning with observation
    
    Model->>Environment: Finish(final_answer)
    Environment->>User: Final answer
```

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:456-464](), [toolbench/inference/Downstream_tasks/rapidapi.py:301-329]()

## Multi-Tool Inference

Multi-tool inference uses the Depth-First Search (DFS) tree search algorithm to explore multiple possible tool usage paths.

### DFS Algorithm

When running with a `DFS` method (e.g., `DFS_w3` for width 3), the system:

1. Provides the model with a query and descriptions of all available tools
2. The model generates multiple possible reasoning paths and tool calls
3. Each path is explored to a certain depth based on the tree beam size
4. The paths are prioritized based on their potential to lead to a correct answer
5. The process continues until a final answer is reached in one of the paths

```mermaid
flowchart TD
    subgraph "DFS Tree Search"
        Root["Root Node (Query)"]
        Root -->|"thought 1"| Path1["Path 1"]
        Root -->|"thought 2"| Path2["Path 2"]
        Root -->|"thought 3"| Path3["Path 3"]
        
        Path1 -->|"tool call"| Tool1["Tool A Execution"]
        Tool1 -->|"observation"| Obs1["Observation 1"]
        Obs1 -->|"reasoning"| More1["Further Paths..."]
        
        Path2 -->|"tool call"| Tool2["Tool B Execution"]
        Tool2 -->|"observation"| Obs2["Observation 2"] 
        Obs2 -->|"reasoning"| More2["Further Paths..."]
        
        Path3 -->|"tool call"| Tool3["Tool C Execution"]
        Tool3 -->|"observation"| Obs3["Observation 3"]
        Obs3 -->|"reasoning"| Finish["Finish(final_answer)"]
    end
```

The parameter `tree_beam_size` controls how many branches are explored at each level.

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:465-478]()

## Tool Execution Process

When a tool is called during inference, the following process occurs:

```mermaid
flowchart LR
    Model["ToolLLaMA Model"] -->|"1. Call tool with parameters"| Wrapper["rapidapi_wrapper"]
    Wrapper -->|"2. Format API request"| APICall["RapidAPI Call"]
    APICall -->|"3. Send request"| Server["RapidAPI Server"]
    Server -->|"4. Return response"| APICall
    APICall -->|"5. Process response"| Wrapper
    Wrapper -->|"6. Return observation"| Model
```

The `_step` method in `rapidapi_wrapper` handles the tool execution:

1. Receives the tool name and parameters from the model
2. Finds the matching tool in the available tools
3. Prepares the API call with the correct format
4. Sends the request to the RapidAPI server
5. Processes the response and handles any errors
6. Returns the observation to the model

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:280-388](), [toolbench/inference/server.py:129-165]()

## Using the Inference Pipeline

To use the inference pipeline, you need to:

1. Create a query JSON file with the desired tools
2. Configure the pipeline with the appropriate method and parameters
3. Run the pipeline

### Command Line Example

```bash
python toolbench/inference/qa_pipeline.py \
  --backbone_model toolllama \
  --model_path /path/to/model \
  --tool_root_dir /path/to/tools \
  --method CoT@1 \  # for single-tool or DFS_w3 for multi-tool with width 3
  --input_query_file /path/to/queries.json \
  --output_answer_file /path/to/output
```

### Method Selection

To choose between single-tool and multi-tool inference, set the `--method` parameter:

| Method | Description |
|--------|-------------|
| `CoT@1` | Single-tool inference with Chain of Thought |
| `DFS_w3` | Multi-tool inference with DFS and beam width 3 |
| `DFS_w5` | Multi-tool inference with DFS and beam width 5 |

The `w` parameter controls the number of branches explored at each level of the tree.

Sources: [toolbench/inference/qa_pipeline.py:11-33](), [toolbench/inference/Downstream_tasks/rapidapi.py:465-478]()

## Inference Pipeline Workflow

The complete workflow of the inference pipeline is shown below:

```mermaid
flowchart TD
    subgraph "Inference Pipeline Workflow"
        Start[/"Start Inference"/] --> LoadArgs["Parse Arguments"]
        LoadArgs --> CreateRunner["Create pipeline_runner"]
        CreateRunner --> LoadModel["Load ToolLLaMA Model"]
        LoadModel --> PrepareTask["Generate Task List"]
        PrepareTask --> ProcessQueries["Process Each Query"]
        
        ProcessQueries --> CreateEnv["Create rapidapi_wrapper environment"]
        CreateEnv --> SelectMethod["Select inference method (CoT/DFS)"]
        SelectMethod --> RunInference["Run inference algorithm"]
        RunInference --> CollectResults["Collect and save results"]
        CollectResults --> End[/"End Inference"/]
        
        subgraph "Tool Execution (per step)"
            RunInference --> ModelGenerate["Model generates action"]
            ModelGenerate --> ExecuteTool["Execute tool via rapidapi_wrapper"]
            ExecuteTool --> GetResponse["Get API response"]
            GetResponse --> ProcessObs["Process observation"]
            ProcessObs --> FeedToModel["Feed observation to model"]
            FeedToModel --> CheckFinish["Check if finished"]
            CheckFinish --> |"No"| ModelGenerate
            CheckFinish --> |"Yes"| CollectResults
        end
    end
```

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:484-529](), [toolbench/inference/Downstream_tasks/rapidapi.py:531-552]()

## Key Implementation Details

### Tool Loading and Formatting

The `rapidapi_wrapper` class handles loading tools from the provided JSON data and converting them to the function-calling format:

1. It takes a query JSON with API specifications
2. Loads the tool descriptions from the `tool_root_dir`
3. Converts each API to an OpenAI function format
4. Adds a special "Finish" function for ending the interaction

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:55-113](), [toolbench/inference/Downstream_tasks/rapidapi.py:185-266]()

### Model Initialization

The `pipeline_runner` class handles loading the appropriate model:

1. It supports multiple model types including ToolLLaMA models
2. For ToolLLaMA, it handles sequence length expansion
3. It supports both full model loading and LoRA adapters

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:400-412](), [toolbench/model/model_adapter.py:89-174]()

### Error Handling During Tool Execution

The system includes extensive error handling for API calls:

1. Handling API errors and timeouts
2. Rate limiting and subscription issues
3. Special error codes for different failure scenarios
4. Observation compression for handling large API responses

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:280-388](), [toolbench/inference/server.py:34-77]()

## Conclusion

The single-tool and multi-tool inference capabilities in ToolBench provide flexible ways to solve tasks using external tools. The Chain of Thought algorithm excels at straightforward tasks that require a single tool, while the DFS tree search algorithm enables complex problem-solving by combining multiple tools with a sophisticated exploration strategy.

For more information on the specific inference algorithms, see [Inference Algorithms](#5.3). For information about using these inference capabilities through a web interface, see [Web Server Interface](#5.4).

---

# Page: Open-Domain Inference

# Open-Domain Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [toolbench/inference/LLM/llama_model.py](toolbench/inference/LLM/llama_model.py)
- [toolbench/inference/LLM/tool_llama_lora_model.py](toolbench/inference/LLM/tool_llama_lora_model.py)
- [toolbench/inference/LLM/tool_llama_model.py](toolbench/inference/LLM/tool_llama_model.py)
- [toolbench/inference/qa_pipeline_open_domain.py](toolbench/inference/qa_pipeline_open_domain.py)
- [toolbench/retrieval/api_evaluator.py](toolbench/retrieval/api_evaluator.py)
- [toolbench/retrieval/train.py](toolbench/retrieval/train.py)

</details>



## Purpose and Scope

This document describes the open-domain inference system in ToolBench, which enables the framework to answer user queries by dynamically selecting relevant tools (APIs) at runtime rather than using a predefined set of tools. Unlike single-tool or multi-tool inference covered in [Single-Tool and Multi-Tool Inference](#5.1), open-domain inference adds a retrieval component that identifies the most relevant APIs for a given query from a large corpus of available tools.

## Overview

Open-domain inference extends the standard ToolBench inference pipeline by integrating an API retrieval system before the reasoning process. This allows the model to work with a much larger set of potential tools, selecting only the most relevant ones for each specific query.

```mermaid
flowchart LR
    subgraph "Open-Domain Inference Pipeline"
        direction LR
        UserQuery["User Query"] --> Retriever["API Retriever"]
        Retriever --> |"Top-K APIs"| QAPipeline["QA Pipeline"]
        QAPipeline --> |"Uses"| ToolLLM["ToolLLaMA Model"]
        ToolLLM --> |"Generates Actions"| Execution["Tool Execution"]
        Execution --> |"Results"| QAPipeline
        QAPipeline --> |"Final Answer"| Response["Response"]
    end
```

Sources: [toolbench/inference/qa_pipeline_open_domain.py:1-36]()

## System Architecture

The open-domain inference system consists of two main components:

1. **API Retrieval System**: Finds relevant APIs from a corpus based on the user query
2. **Standard Inference Pipeline**: Processes the query using the retrieved APIs

```mermaid
flowchart TD
    subgraph "Open-Domain System"
        direction TB
        Input["User Input"] --> OpenDomainRunner["pipeline_runner with add_retrieval=True"]
        
        subgraph "Retrieval Component"
            OpenDomainRunner --> |"1. Query"| APIRetriever["API Retrieval System"]
            APIRetriever --> |"Uses"| EmbeddingModel["Sentence Transformer Model"]
            APICorpus["API Corpus (TSV)"] --> APIRetriever
            APIRetriever --> |"2. Retrieved APIs"| OpenDomainRunner
        end
        
        subgraph "Inference Component"
            OpenDomainRunner --> |"3. Query + APIs"| ModelInference["LLM Inference"]
            ModelInference --> |"4. Tool Calls"| APIExecution["API Execution"]
            APIExecution --> |"5. Results"| ModelInference
            ModelInference --> |"6. Final Answer"| Output["Output Response"]
        end
    end
```

Sources: [toolbench/inference/qa_pipeline_open_domain.py:5-34](), [toolbench/retrieval/api_evaluator.py:58-139]()

## Open-Domain Pipeline Configuration

The open-domain inference pipeline is initialized through the `qa_pipeline_open_domain.py` script with specific parameters for the retrieval component:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `corpus_tsv_path` | Path to the corpus of API descriptions | Required |
| `retrieval_model_path` | Path to the trained retrieval model | Required |
| `retrieved_api_nums` | Number of APIs to retrieve per query | 5 |
| `backbone_model` | LLM to use (toolllama, chatgpt_function, davinci) | "toolllama" |
| `method` | Reasoning method (CoT@n, Reflexion@n, BFS, DFS, UCT_vote) | "CoT@1" |

Sources: [toolbench/inference/qa_pipeline_open_domain.py:9-30]()

## API Retrieval System

The API retrieval system uses a sentence transformer model to match user queries with the most relevant APIs from a corpus.

### Retrieval Model Architecture

The retrieval model is based on the SentenceTransformer framework and applies a dense retrieval approach:

```mermaid
flowchart LR
    Query["Query Text"] --> Encoder["Sentence Transformer Encoder"]
    APIDesc["API Descriptions"] --> Encoder
    Encoder --> QueryEmb["Query Embedding"]
    Encoder --> APIEmbs["API Embeddings"]
    QueryEmb --> CosSim["Cosine Similarity"]
    APIEmbs --> CosSim
    CosSim --> Ranking["Ranked API List"]
    Ranking --> TopK["Top-K APIs"]
```

Sources: [toolbench/retrieval/train.py:66-69](), [toolbench/retrieval/api_evaluator.py:95-101]()

### Retrieval Process

1. The user query is encoded using the retrieval model
2. Cosine similarity is computed between the query embedding and all API embeddings in the corpus
3. APIs are ranked by similarity score
4. The top-K APIs (default: 5) are selected and passed to the inference pipeline

Sources: [toolbench/retrieval/api_evaluator.py:142-184]()

## Integration with Inference Pipeline

Once the relevant APIs are retrieved, they are processed by the standard inference pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "pipeline_runner"
    participant Retriever as "API Retriever"
    participant LLM as "ToolLLaMA Model"
    participant API as "RapidAPI Service"
    
    User->>Pipeline: Query
    Pipeline->>Retriever: Retrieve relevant APIs
    Retriever-->>Pipeline: Top-K APIs
    
    loop Reasoning Process
        Pipeline->>LLM: Query + Retrieved APIs
        LLM-->>Pipeline: Action (API call)
        Pipeline->>API: Execute API call
        API-->>Pipeline: API response
        Pipeline->>LLM: Update with API response
    end
    
    LLM-->>Pipeline: Final answer
    Pipeline->>User: Response
```

Sources: [toolbench/inference/qa_pipeline_open_domain.py:34-35]()

## LLM Integration

The open-domain inference system works with various LLM backends:

1. **ToolLLaMA**: Fine-tuned LLaMA model for tool use
2. **ToolLLaMA-LoRA**: Parameter-efficient version using LoRA
3. **OpenAI Models**: Through API (if specified)

The LLM processes the user query along with the retrieved API descriptions and generates the appropriate API calls based on its reasoning.

Sources: [toolbench/inference/LLM/tool_llama_model.py:18-124](), [toolbench/inference/LLM/tool_llama_lora_model.py:19-132](), [toolbench/inference/LLM/llama_model.py:17-116]()

## Running Open-Domain Inference

To run open-domain inference:

```bash
python toolbench/inference/qa_pipeline_open_domain.py \
    --corpus_tsv_path /path/to/retrieval_corpus \
    --retrieval_model_path /path/to/retrieval_model \
    --retrieved_api_nums 5 \
    --backbone_model toolllama \
    --model_path /path/to/model \
    --tool_root_dir /path/to/tools \
    --method CoT@1
```

Sources: [toolbench/inference/qa_pipeline_open_domain.py:8-35]()

## Evaluation Methods

The API retrieval component is evaluated using NDCG (Normalized Discounted Cumulative Gain) metrics, which measure the quality of the ranked API retrievals:

- NDCG@1: Quality of the top result
- NDCG@3: Quality of the top three results
- NDCG@5: Quality of the top five results

Sources: [toolbench/retrieval/api_evaluator.py:42-55](), [toolbench/retrieval/api_evaluator.py:203-205]()

## Differences from Standard Inference

| Feature | Standard Inference | Open-Domain Inference |
|---------|-------------------|----------------------|
| Tool Selection | Predefined set of tools | Dynamically retrieved from corpus |
| Initial Setup | Tools specified manually | Tools retrieved automatically |
| Corpus Required | No | Yes, to retrieve from |
| Retrieval Model | Not required | Required |
| Use Case | Known tool set | Exploring large API space |

Sources: [toolbench/inference/qa_pipeline_open_domain.py:1-36]()

## Data Format for API Corpus

The API corpus is stored in a TSV file with the following format:

| Column | Description |
|--------|-------------|
| ID | Unique identifier for the API |
| Name | API name |
| Description | Detailed description of the API functionality |
| Parameters | API parameters and their descriptions |
| Return Value | Description of what the API returns |

Sources: [toolbench/retrieval/train.py:76-77]()

## Training a Custom Retrieval Model

A custom retrieval model can be trained using the provided training script:

```bash
python toolbench/retrieval/train.py \
    --data_path /path/to/training/data \
    --model_name bert-base-uncased \
    --output_path /path/to/save/model \
    --num_epochs 5 \
    --train_batch_size 32 \
    --learning_rate 2e-5 \
    --warmup_steps 500 \
    --max_seq_length 256
```

Sources: [toolbench/retrieval/train.py:18-107]()

---

# Page: Inference Algorithms

# Inference Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [toolbench/inference/Algorithms/DFS.py](toolbench/inference/Algorithms/DFS.py)
- [toolbench/inference/Algorithms/base_search.py](toolbench/inference/Algorithms/base_search.py)
- [toolbench/inference/Algorithms/single_chain.py](toolbench/inference/Algorithms/single_chain.py)
- [toolbench/inference/Downstream_tasks/rapidapi.py](toolbench/inference/Downstream_tasks/rapidapi.py)
- [toolbench/inference/callbacks/ServerEventCallback.py](toolbench/inference/callbacks/ServerEventCallback.py)
- [toolbench/inference/qa_pipeline.py](toolbench/inference/qa_pipeline.py)
- [toolbench/inference/server.py](toolbench/inference/server.py)

</details>



This page documents the inference algorithms used in the ToolBench framework. These algorithms control how the language models explore and utilize tools to solve user queries. For information about the broader inference pipeline, see [Inference Pipeline](#5), and for specific details about handling single/multi-tool or open-domain scenarios, refer to [Single-Tool and Multi-Tool Inference](#5.1) and [Open-Domain Inference](#5.2).

## Overview of Inference Algorithms

ToolBench implements two main algorithms for inference:

1. **Chain-of-Thought (CoT)** - A sequential reasoning approach that follows a single path
2. **Depth-First Search (DFS)** - A tree-based search algorithm that explores multiple paths with optional filtering

These algorithms govern how the language model interacts with tools, makes decisions, and generates responses. Both are implemented as subclasses of the `base_search_method` class, ensuring a common interface for the inference pipeline.

Sources: [toolbench/inference/Algorithms/base_search.py:3-33](), [toolbench/inference/Algorithms/DFS.py:12-17](), [toolbench/inference/Algorithms/single_chain.py:7-9]()

## Algorithm Architecture

```mermaid
classDiagram
    class base_search_method {
        +__init__(llm, io_func, process_id, callbacks)
        +to_json(answer, process)
        +start(**args)
    }
    
    class single_chain {
        +__init__(llm, io_func, extra_prefix, process_id, start_message_list)
        +restart()
        +to_json(answer, process)
        +to_json_single()
        +start(single_chain_max_step, pass_at, answer)
        +do_chain(now_node, single_chain_max_step)
    }
    
    class DFS_tree_search {
        +__init__(llm, io_func, process_id, callbacks)
        +restart()
        +send_agent_chain_end(depth, agent_block_ids, chain_block_ids)
        +to_json(answer, process)
        +start(single_chain_max_step, tree_beam_size, max_query_count, answer, with_filter)
        +DFS(now_node, single_chain_max_step, tree_beam_size, max_query_count, answer, with_filter)
    }
    
    base_search_method <|-- single_chain
    base_search_method <|-- DFS_tree_search
```

Sources: [toolbench/inference/Algorithms/base_search.py:3-33](), [toolbench/inference/Algorithms/single_chain.py:7-20](), [toolbench/inference/Algorithms/DFS.py:12-26]()

## Chain-of-Thought (CoT) Algorithm

The Chain-of-Thought algorithm implements a sequential reasoning approach where the model follows a single path of thought to solve a problem.

### Implementation

CoT is implemented in the `single_chain` class, which:

1. Initializes with an LLM and IO interface
2. Maintains a tree structure, but effectively follows a single path
3. Iteratively generates thoughts, actions, and observations
4. Terminates when reaching a terminal state or maximum steps

### Algorithm Flow

```mermaid
flowchart TD
    Start["Initialize Chain"] --> SetupMessages["Set up system/user messages"]
    SetupMessages --> GenerateResponse["Generate LLM response"]
    GenerateResponse --> ParseResponse["Parse response"]
    
    ParseResponse -->|"Contains thought"| AddThought["Add thought node"]
    ParseResponse -->|"Contains function call"| AddAction["Add action node"]
    
    AddThought --> CheckTermination["Check termination conditions"]
    
    AddAction --> AddActionInput["Add action input node"]
    AddActionInput --> ExecuteTool["Execute tool"]
    ExecuteTool --> ObserveResult["Record observation"]
    ObserveResult --> CheckTermination
    
    CheckTermination -->|"Terminal or max steps"| Return["Return terminal node"]
    CheckTermination -->|"Continue"| GenerateResponse
```

Sources: [toolbench/inference/Algorithms/single_chain.py:94-188]()

### Configuration Parameters

The CoT algorithm accepts the following parameters:

- `single_chain_max_step`: Maximum number of reasoning steps allowed
- `pass_at`: Number of attempts to make before giving up (default: 1)
- `answer`: Number of successful answers needed before terminating (default: 1)

CoT is selected by specifying a method string like `"CoT@1"`, where the number after `@` represents the `pass_at` parameter.

Sources: [toolbench/inference/Algorithms/single_chain.py:72-91](), [toolbench/inference/Downstream_tasks/rapidapi.py:457-463]()

## Depth-First Search (DFS) Algorithm

The DFS algorithm implements a tree-based search approach that explores multiple reasoning paths to find a solution.

### Implementation

DFS is implemented in the `DFS_tree_search` class, which:

1. Constructs and traverses a search tree
2. Uses LLM to generate and rank potential paths
3. Supports both standard DFS and a variant without filtering (DFSDT)
4. Employs callbacks to track progress

### Algorithm Flow

```mermaid
flowchart TD
    Start["Initialize Tree"] --> GenerateNodes["Generate child nodes"]
    GenerateNodes --> RankNodes["Rank nodes (if with_filter=True)"]
    RankNodes --> SelectNode["Select node to explore"]
    
    SelectNode --> RecursiveCall["Recursive DFS call"]
    RecursiveCall -->|"Terminal node found"| HandleTerminal["Record terminal node"]
    RecursiveCall -->|"Non-terminal, continue"| BacktrackCheck["Check if need to backtrack"]
    
    HandleTerminal -->|"Enough answers found"| Return["Return results"]
    HandleTerminal -->|"Need more answers"| BacktrackMore["Backtrack to explore more paths"]
    
    BacktrackCheck -->|"Continue with current path"| SelectNextNode["Select next node"]
    BacktrackCheck -->|"Backtrack needed"| BacktrackPath["Backtrack up tree"]
    
    BacktrackMore --> SelectNextNode
    BacktrackPath --> SelectNextNode
    
    SelectNextNode --> RecursiveCall
```

Sources: [toolbench/inference/Algorithms/DFS.py:94-118](), [toolbench/inference/Algorithms/DFS.py:120-357]()

### Filtering Mechanism

The DFS algorithm offers two modes of operation:

1. **With Filtering (Normal DFS)** - Generates multiple child nodes at each step, ranks them using the LLM, and explores them in order of ranking
2. **Without Filtering (DFSDT)** - Follows a preorder traversal of the tree without ranking nodes

The filtering mechanism is important for balancing exploration breadth versus depth. When enabled, it uses the language model to compare candidate nodes and prioritize the most promising paths.

Sources: [toolbench/inference/Algorithms/DFS.py:16-20](), [toolbench/inference/Algorithms/DFS.py:322-343]()

### Configuration Parameters

The DFS algorithm accepts the following parameters:

- `single_chain_max_step`: Maximum depth of the tree
- `tree_beam_size`: Number of child nodes to generate per layer
- `max_query_count`: Maximum number of LLM queries before terminating
- `answer`: Number of "give_answer" nodes needed before terminating
- `with_filter`: Whether to use node filtering (true for standard DFS, false for DFSDT)

DFS is selected by specifying a method string like `"DFS_w3"` (DFS with width 3) or `"DFS_woFilter_w3"` (DFSDT with width 3).

Sources: [toolbench/inference/Algorithms/DFS.py:94-102](), [toolbench/inference/Downstream_tasks/rapidapi.py:464-478]()

## Tree Node Structure

Both algorithms operate on a tree structure where nodes represent different elements in the reasoning process:

```mermaid
classDiagram
    class tree_node {
        +node_type: string
        +description: string
        +observation: string
        +observation_code: int
        +is_terminal: boolean
        +pruned: boolean
        +messages: list
        +children: list
        +father: tree_node
        +io_state: base_env
    }
    
    class my_tree {
        +root: tree_node
    }
    
    my_tree o-- tree_node
```

The tree nodes can have the following types:
- "Thought" - Represents model's reasoning
- "Action" - Represents a tool to be called
- "Action Input" - Represents the input to a tool
- "Root" - The starting point of the tree

Sources: [toolbench/inference/Algorithms/DFS.py:212-226](), [toolbench/inference/Algorithms/DFS.py:240-254](), [toolbench/inference/Algorithms/DFS.py:255-278]()

## Algorithm Selection and Integration

The algorithm used for inference is selected through the `method_converter` function in the pipeline runner, which:

1. Takes the specified method string (e.g., "CoT@1" or "DFS_w3")
2. Parses parameters from the method string
3. Initializes the appropriate algorithm with the correct configuration
4. Executes the algorithm and returns the result

```mermaid
flowchart LR
    Input["User Query"] --> Pipeline["pipeline_runner"]
    Pipeline --> Wrapper["rapidapi_wrapper"]
    Wrapper --> Converter["method_converter"]
    
    Converter -->|"method starts with CoT"| CoT["single_chain"]
    Converter -->|"method starts with DFS"| DFS["DFS_tree_search"]
    
    CoT --> Result["Result/Answer"]
    DFS --> Result
```

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:445-482](), [toolbench/inference/Downstream_tasks/rapidapi.py:484-529]()

## Callbacks and Monitoring

Both algorithms support a callback system that enables monitoring and logging of the inference process. The callbacks track:

1. Tool retrieval start/end
2. Chain start/end
3. LLM request start/end
4. Agent actions
5. Tool execution start/end

This is particularly important for the web server interface, which uses these callbacks to provide real-time updates on the inference process.

Sources: [toolbench/inference/callbacks/ServerEventCallback.py:1-188](), [toolbench/inference/Algorithms/DFS.py:184-187](), [toolbench/inference/Algorithms/DFS.py:191-194](), [toolbench/inference/Algorithms/DFS.py:234-238](), [toolbench/inference/Algorithms/DFS.py:262-267](), [toolbench/inference/Algorithms/DFS.py:281-285]()

## Terminal Conditions and Result Handling

Both algorithms need to determine when to terminate and how to process results:

1. **Terminal Conditions**:
   - Reaching a final answer (status code 3)
   - User choice to give up (status code 4)
   - Maximum steps or queries reached
   - Error conditions (various status codes)

2. **Result Handling**:
   - Collecting terminal nodes
   - Generating JSON representation of the process
   - Extracting final answers

Sources: [toolbench/inference/Algorithms/DFS.py:131-142](), [toolbench/inference/Algorithms/DFS.py:49-92](), [toolbench/inference/Algorithms/single_chain.py:29-60]()

## Status Code System

The algorithms use a status code system to track the state of tool execution:

| Code | Meaning |
|------|---------|
| 0 | Normal response |
| 1 | No corresponding API name (hallucination) |
| 2 | Error in the input |
| 3 | Final answer generated |
| 4 | Model decides to prune the path |
| 5 | API call timeout |
| 6-12 | Various API error conditions |

These status codes drive decision-making in the algorithms, determining when to continue exploration, when to prune paths, and when to return final answers.

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:287-301](), [toolbench/inference/Downstream_tasks/rapidapi.py:302-329](), [toolbench/inference/Downstream_tasks/rapidapi.py:369-387]()

## Performance and Trade-offs

The choice between CoT and DFS involves trade-offs:

1. **Chain-of-Thought (CoT)**:
   - Simpler, faster execution
   - Less exploration, potentially missing better solutions
   - Good for straightforward tasks with clear paths

2. **Depth-First Search (DFS)**:
   - More thorough exploration of possible solutions
   - Higher computational cost (more LLM queries)
   - Better for complex tasks with multiple possible approaches
   - Filtering mechanism helps balance exploration vs. exploitation

The performance of these algorithms can be evaluated using the ToolEval framework, which compares different approaches on standard benchmarks.

Sources: [toolbench/inference/Downstream_tasks/rapidapi.py:457-478]()

---

# Page: Web Server Interface

# Web Server Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/inference_chatgpt_pipeline_w_rapidapi_key.sh](scripts/inference_chatgpt_pipeline_w_rapidapi_key.sh)
- [toolbench/inference/toolbench_server.py](toolbench/inference/toolbench_server.py)

</details>



This document describes the Web Server Interface component of the ToolBench framework, which provides a HTTP-based interface for accessing the tool-augmented language model capabilities. The Web Server Interface wraps the QA Pipeline system and exposes endpoints that allow for real-time interaction with the ToolLLaMA models and tool execution through a web API.

For information about the underlying inference algorithms used by this server, see [Inference Algorithms](#5.3). For details about the open-domain inference capabilities, see [Open-Domain Inference](#5.2).

## Overview

The Web Server Interface is implemented as a Flask application that provides streaming API endpoints for sending queries to the ToolLLaMA models and receiving responses in real-time. The server handles concurrent requests, manages model resources, and streams intermediate results back to clients as they become available.

```mermaid
flowchart TD
    subgraph "Web Server Interface"
        Flask["Flask App\n(toolbench_server.py)"]
        ServerCallback["ServerEventCallback"]
        Model["Model Class"]
        Stream["/stream Endpoint"]
        Methods["/methods Endpoint"]
    end

    subgraph "Inference Pipeline"
        Pipeline["QA Pipeline\n(pipeline_runner)"]
        LLM["Backbone Model\n(ToolLLaMA)"]
        Retriever["API Retriever"]
    end

    Client["Client Application"] -->|"HTTP Request\n(query, method, top_k)"| Stream
    Stream -->|"Invoke\nrun_pipeline"| Model
    Model -->|"Initialize"| Pipeline
    Model -->|"Load"| LLM
    Model -->|"Load"| Retriever
    Pipeline -->|"Execute Query"| LLM
    Pipeline -->|"Find Relevant APIs"| Retriever
    Pipeline -->|"Generate Responses"| ServerCallback
    ServerCallback -->|"Queue Results"| Model
    Model -->|"Stream JSON Results"| Stream
    Stream -->|"HTTP Streaming Response"| Client
    Client -->|"Get Available Methods"| Methods
```

Sources: [toolbench/inference/toolbench_server.py:1-177]()

## Server Architecture

The Web Server Interface is designed around a `Model` class that encapsulates the pipeline functionality and a set of Flask routes that expose this functionality via HTTP endpoints.

### Core Components

```mermaid
classDiagram
    class Flask_App {
        +route /stream
        +route /methods
        +run()
    }
    
    class Model {
        -inuse: bool
        -pipeline
        -llm
        -retriever
        -query_id: int
        -queue: Queue
        -callback: ServerEventCallback
        +__init__(gpu)
        +run_pipeline(user_input, method, top_k)
        +get_queue()
        +get_args()
    }
    
    class ServerEventCallback {
        -queue: Queue
        +on_tool_start()
        +on_tool_end()
        +on_request_end()
        +on_agent_action()
        +on_agent_observation()
    }
    
    class QA_Pipeline {
        +run_single_task()
        +get_backbone_model()
        +get_retriever()
    }
    
    Flask_App --> Model : creates
    Model --> ServerEventCallback : uses
    Model --> QA_Pipeline : initializes
    ServerEventCallback --> Model : updates queue
```

Sources: [toolbench/inference/toolbench_server.py:18-96](), [toolbench/inference/toolbench_server.py:101-167]()

### Model Class

The `Model` class serves as the core of the server, responsible for:

1. Initializing the pipeline with the specified arguments
2. Loading the language model (ToolLLaMA) and retriever
3. Managing the execution queue for handling requests
4. Running pipeline tasks based on user input
5. Streaming results back to clients

The class maintains state about whether the model is currently in use to prevent concurrent access to the same model instance.

Sources: [toolbench/inference/toolbench_server.py:18-96]()

### Streaming Architecture

The server implements a streaming response pattern that allows clients to receive partial results in real-time as the model generates them:

```mermaid
sequenceDiagram
    participant Client
    participant Stream as /stream Endpoint
    participant Model
    participant Pipeline
    participant Queue
    participant Callback as ServerEventCallback

    Client->>Stream: POST {text, method, top_k}
    activate Stream
    
    Stream->>Model: Check if model is in use
    
    Stream->>Model: Start run_pipeline in background thread
    activate Model
    
    Model->>Pipeline: run_single_task
    activate Pipeline
    
    loop Throughout execution
        Pipeline->>Callback: Report events (tools, actions, etc.)
        Callback->>Queue: Add event to queue
        Model->>Queue: Check for new events
        Model->>Stream: Stream event as JSON
        Stream->>Client: Send streamed JSON event
    end
    
    Pipeline->>Callback: Report request_end
    deactivate Pipeline
    Callback->>Queue: Add end event to queue
    Model->>Queue: Get end event
    Model->>Stream: Send final JSON
    deactivate Model
    
    Stream->>Client: Close stream
    deactivate Stream
```

Sources: [toolbench/inference/toolbench_server.py:101-157]()

## API Endpoints

The Web Server Interface provides two main HTTP endpoints:

### `/stream` Endpoint

This endpoint accepts POST requests with JSON data containing:
- `text`: The user query to process
- `method`: The inference method to use (e.g., "DFS_woFilter_w2", "CoT@1")
- `top_k`: The number of API tools to retrieve and consider

It returns a streaming response where each line is a JSON object representing an event in the inference process, such as:
- Tool selection events
- Tool execution events
- Observation events
- Final answer events

Sources: [toolbench/inference/toolbench_server.py:101-157]()

### `/methods` Endpoint

This endpoint returns a list of available inference methods that can be used with the `/stream` endpoint. Currently, it appears to only support the "DFS_woFilter_w2" method.

Sources: [toolbench/inference/toolbench_server.py:159-167]()

## Request Flow and Processing

The request handling process follows these steps:

1. Client sends a POST request to `/stream` with the query parameters
2. Server checks if the model is currently in use
   - If in use, returns a 409 Conflict error
   - If available, marks the model as in use
3. Server starts a background thread to run the pipeline
4. Pipeline executes the query using the specified method
5. Events from the pipeline execution are added to a queue via the callback
6. Server continuously checks the queue and streams events to the client
7. When execution completes, a final event is sent and the stream closes
8. Model is marked as available for the next request

Sources: [toolbench/inference/toolbench_server.py:111-155]()

## Configuration

The server is configured through command-line arguments processed by the `get_args` method in the `Model` class. Key configuration options include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model_path` | Path to the ToolLLaMA model | Required |
| `--tool_root_dir` | Directory containing tool definitions | Required |
| `--backbone_model` | Model type (toolllama, chatgpt_function, davinci) | "toolllama" |
| `--method` | Inference method | "CoT@1" |
| `--retrieved_api_nums` | Number of APIs to retrieve | 5 |
| `--lora` | Whether to use LoRA fine-tuning | False |
| `--lora_path` | Path to LoRA weights | Optional |
| `--rapidapi_key` | RapidAPI key for tool execution | Optional |
| `--use_rapidapi_key` | Whether to use a custom RapidAPI key | False |

Sources: [toolbench/inference/toolbench_server.py:68-96](), [scripts/inference_chatgpt_pipeline_w_rapidapi_key.sh:1-17]()

## Usage

The server is designed to be run as a standalone Flask application. It can be started using:

```
python toolbench/inference/toolbench_server.py --model_path <path_to_model> --tool_root_dir <path_to_tools>
```

By default, the server runs on port 5000 and binds to all network interfaces (0.0.0.0).

A typical client interaction would involve:

1. Making a POST request to `/stream` with the query parameters
2. Processing the streaming JSON responses as they arrive
3. Displaying or processing the results in real-time

Sources: [toolbench/inference/toolbench_server.py:175-176]()

## Integration with Other Components

The Web Server Interface integrates with several other components of the ToolBench system:

```mermaid
flowchart TD
    subgraph "Web Server Interface"
        Server["toolbench_server.py"]
    end
    
    subgraph "Inference Systems"
        QAPipeline["QA Pipeline\n(qa_pipeline.py)"]
        InferenceAlgorithms["Inference Algorithms\n(DFS, CoT, etc.)"]
    end
    
    subgraph "Model Systems"
        ToolLLM["ToolLLaMA Model"]
    end
    
    subgraph "API Systems"
        Retriever["API Retriever"]
        RapidAPI["RapidAPI Service"]
    end
    
    Server -->|"Wraps"| QAPipeline
    QAPipeline -->|"Uses"| InferenceAlgorithms
    QAPipeline -->|"Loads"| ToolLLM
    QAPipeline -->|"Uses"| Retriever
    QAPipeline -->|"Executes Calls to"| RapidAPI
```

Sources: [toolbench/inference/toolbench_server.py:24-30]()

## Limitations and Considerations

1. **Concurrency**: The current implementation only supports one active query at a time. If a request comes in while the model is in use, it returns a 409 Conflict error.

2. **Resource Management**: The server loads the model and retriever during initialization, which requires sufficient memory and may take time depending on the model size.

3. **Error Handling**: Basic error handling is implemented, but production deployments would benefit from more robust error management.

4. **Authentication**: No authentication mechanism is implemented in the server code provided. Production deployments should implement appropriate authentication.

5. **Scalability**: For handling multiple concurrent users, a more sophisticated deployment architecture with multiple server instances would be needed.

Sources: [toolbench/inference/toolbench_server.py:111-155]()

## Summary

The Web Server Interface provides a straightforward way to interact with ToolBench's inference capabilities through HTTP. It wraps the QA Pipeline in a Flask server that streams results in real-time, allowing for interactive use of the tool-augmented language models. The server is designed to be easily configurable and can be integrated into larger applications or services that need access to ToolLLaMA's capabilities.

---

# Page: Tool Evaluation (ToolEval)

# Tool Evaluation (ToolEval)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/.DS_Store](assets/.DS_Store)
- [assets/instructiongeneration.png](assets/instructiongeneration.png)
- [assets/performance.png](assets/performance.png)
- [docs/index.html](docs/index.html)
- [toolbench/tooleval/README.md](toolbench/tooleval/README.md)
- [toolbench/tooleval/README_ZH.md](toolbench/tooleval/README_ZH.md)
- [toolbench/tooleval/evaluators/registered_cls/utils.py](toolbench/tooleval/evaluators/registered_cls/utils.py)

</details>



ToolEval is an automatic evaluation framework for assessing language models with tool-using capabilities. Inspired by AlpacaEval, ToolEval provides standardized metrics to measure how effectively models can use tools to solve tasks. This document covers the design, implementation, and usage of the ToolEval framework within the ToolBench ecosystem.

For information on the inference pipeline that generates the predictions to be evaluated, see [Inference Pipeline](#5) and its sub-pages.

## Overview

ToolEval addresses the challenge of evaluating tool-using language models by providing:

1. **Standardized Metrics**: Objective measurements to compare different models and approaches
2. **Automated Evaluation**: Reduces the need for time-consuming human evaluation
3. **Reproducible Results**: Consistent methodology for fair comparison

The framework has been validated to show high agreement with human evaluators - 87.1% agreement on pass rate and 80.3% agreement on win rate evaluation.

```mermaid
flowchart TB
    subgraph "ToolEval Framework"
        direction TB
        eval["Evaluation Process"]
        metrics["Evaluation Metrics"]
        results["Results & Leaderboard"]
        
        eval --> metrics --> results
    end
    
    subgraph "Evaluation Metrics"
        direction TB
        pass["Pass Rate Evaluation"]
        pref["Preference Evaluation"]
        
        pass --> pref
    end
    
    ModelPredictions[("Model Predictions\n(Action Sequences)")] --> eval
    results --> Leaderboard["ToolBench Leaderboard"]
```

Sources: [toolbench/tooleval/README.md:5-10](). [docs/index.html:97-103]()

## Evaluation Metrics

ToolEval implements two key evaluation metrics to assess model performance:

### Pass Rate

Pass rate measures the proportion of instructions successfully completed within a limited number of OpenAI API calls. This metric indicates the model's basic capability to understand instructions and execute the appropriate tool calls.

The evaluation process:
1. Takes a set of predictions from a model for test instructions
2. Uses an automatic evaluator (powered by ChatGPT) to determine if each prediction successfully completes the instruction
3. Calculates the percentage of successfully completed instructions

### Preference (Win Rate)

Preference evaluation compares pairs of answers from different models on the same instruction. The evaluator determines which answer is better based on predefined criteria. The win rate is the percentage of comparisons where a model's answer is preferred over a baseline model.

The evaluation process:
1. Takes prediction pairs from two models (candidate and reference)
2. Submits both to the evaluator multiple times
3. Calculates the win rate as the percentage of times the candidate model is preferred

```mermaid
flowchart LR
    subgraph "Pass Rate Evaluation"
        direction TB
        model_pred["Model Predictions"] --> pass_eval["Pass Rate Evaluator"]
        pass_eval --> pass_result["Pass Rate Result"]
    end
    
    subgraph "Preference Evaluation"
        direction TB
        candidate["Candidate Model Predictions"] --> pref_eval["Preference Evaluator"]
        reference["Reference Model Predictions"] --> pref_eval
        pref_eval --> win_rate["Win Rate Result"]
    end
    
    pass_result --> Leaderboard["Leaderboard Visualization"]
    win_rate --> Leaderboard
```

Sources: [toolbench/tooleval/README.md:5-10](). [docs/index.html:97-103]()

## Evaluation Process and Usage

The evaluation process involves preparing model predictions, running the evaluation scripts, and analyzing the results.

### Installation

To use ToolEval, first install the required packages:

```bash
pip install -r requirements.txt
```

### Data Preparation

Before evaluation, model predictions must be organized in a specific structure and preprocessed:

1. Create a directory with your model and method name (e.g., `chatgpt_cot`)
2. Inside this directory, create subdirectories for each test subset (G1_instruction, G1_tool, etc.)
3. Place the model predictions in these subdirectories
4. Preprocess the predictions using the conversion script

```mermaid
flowchart TD
    subgraph "Data Preparation Pipeline"
        direction TB
        raw["Raw Model Predictions"] --> organize["Organize Directory Structure"]
        organize --> convert["Convert to Standard Format"]
        convert --> eval_ready["Evaluation-Ready Data"]
    end
    
    subgraph "Directory Structure"
        direction TB
        model_dir["Model Directory (e.g., chatgpt_cot)"]
        test_sets["Test Subset Directories\n(G1_instruction, G1_tool, etc.)"]
        prediction_files["Prediction Files (.json)"]
        
        model_dir --> test_sets --> prediction_files
    end
    
    eval_ready --> PassRate["Pass Rate Evaluation"]
    eval_ready --> Preference["Preference Evaluation"]
```

Sources: [toolbench/tooleval/README.md:19-52]()

### Running Evaluations

#### Pass Rate Evaluation

To evaluate the pass rate of a model:

```bash
python eval_pass_rate.py \
    --converted_answer_path ${CONVERTED_ANSWER_PATH} \
    --save_path ${SAVE_PATH} \
    --reference_model ${CANDIDATE_MODEL} \
    --test_ids ../../data/test_ids/ \
    --max_eval_threads 20 \
    --evaluate_times 4
```

#### Preference Evaluation

To evaluate the preference between two models:

```bash
python eval_preference.py \
    --converted_answer_path ${CONVERTED_ANSWER_PATH} \
    --reference_model ${REFERENCE_MODEL} \
    --output_model ${CANDIDATE_MODEL} \
    --test_ids ../../data/test_ids/ \
    --save_path ${SAVE_PATH} \
    --pass_rate_result_path ${PASS_TARE_PATH} \
    --max_eval_threads 20 \
    --use_pass_rate true \
    --evaluate_times 4
```

Sources: [toolbench/tooleval/README.md:68-105]()

## Evaluation Data Formats

### Input Format for Evaluation

ToolEval requires model predictions to be converted into a standardized format for evaluation. The expected JSON format includes:

```json
[
    {
        "method": "method name",
        "total_steps": int, // integer count of total steps in answer details
        "final_answer": "final answer from the method",
        "answer_details": [{
            "role": "node role, can be system, user, assistant and tool",
            "message": "message for the node",
            "next": [// next steps, can have multiple elements if the node has multiple candidates
                {
                    "role": "",
                    "message": "",
                    "next": [...]
                },
                ... // more candidates
            ]
        }]
    },
    ... // more answers for the given query in the test data
]
```

This format captures the entire interaction sequence, including all steps taken by the model when using tools to solve a task.

Sources: [toolbench/tooleval/README.md:111-131]()

## OpenAI Key Configuration

ToolEval uses OpenAI's API for evaluation. The API keys should be stored in a JSON file:

```json
[
    {
        "username": "your_user_name",
        "passwd": "your_password",
        "api_key": "your_openai_key",
        "organization": "your_organization"
    },
    ...
]
```

The API key file can be specified either through the `API_POOL_FILE` environment variable or as a command-line argument.

Sources: [toolbench/tooleval/README.md:55-66](). [toolbench/tooleval/evaluators/registered_cls/utils.py:29-60]()

## ToolEval Architecture

The following diagram illustrates the core components of the ToolEval framework and their interactions:

```mermaid
classDiagram
    class PassRateEvaluator {
        +evaluate_pass_rate()
        -fn_completions()
    }
    
    class PreferenceEvaluator {
        +evaluate_preference()
        -fn_completions()
    }
    
    class BaseEvaluator {
        +fn_completions()
    }
    
    class OpenAINormalizedEvaluator {
        +fn_completions()
    }
    
    class OpenaiPoolRequest {
        +pool: List[Dict]
        +request()
        +__call__()
    }
    
    BaseEvaluator <|-- OpenAINormalizedEvaluator
    OpenAINormalizedEvaluator <-- PassRateEvaluator
    OpenAINormalizedEvaluator <-- PreferenceEvaluator
    OpenaiPoolRequest <-- OpenAINormalizedEvaluator
    
    PassRateEvaluator --> "eval_pass_rate.py"
    PreferenceEvaluator --> "eval_preference.py"
```

The core components include:

- **BaseEvaluator**: Abstract base class for all evaluators
- **OpenAINormalizedEvaluator**: Implements evaluation using OpenAI models
- **PassRateEvaluator**: Specific evaluator for pass rate metric
- **PreferenceEvaluator**: Specific evaluator for preference/win rate metric
- **OpenaiPoolRequest**: Manages API key rotation and requests to OpenAI API

Sources: [toolbench/tooleval/README.md:140-147](). [toolbench/tooleval/evaluators/registered_cls/utils.py:10-60]()

## ToolEval in the ToolBench Ecosystem

ToolEval is a key component of the ToolBench framework, serving as the evaluation mechanism for model performance. Here's how it fits into the broader ecosystem:

```mermaid
flowchart TD
    subgraph "ToolBench Framework"
        DataCollection["Data Collection"] --> ToolLLM["ToolLLM/ToolLLaMA"]
        ToolLLM --> InferencePipeline["Inference Pipeline"]
        InferencePipeline --> ModelPredictions["Model Predictions"]
        ModelPredictions --> ToolEval["ToolEval"]
        ToolEval --> Leaderboard["Leaderboard Visualization"]
    end
    
    subgraph "ToolEval Components"
        PassRateEval["Pass Rate\n(eval_pass_rate.py)"]
        PrefEval["Preference Evaluation\n(eval_preference.py)"]
        Evaluators["Evaluator Classes\n(registered_cls/)"]
        
        PassRateEval --> Results["Evaluation Results"]
        PrefEval --> Results
        Evaluators --> PassRateEval
        Evaluators --> PrefEval
    end
    
    ModelPredictions --> PassRateEval
    ModelPredictions --> PrefEval
    Results --> Leaderboard
```

Sources: [toolbench/tooleval/README.md:5-10](). [docs/index.html:97-108]()

## Custom Evaluator Creation

ToolEval allows for the creation of custom evaluators to adapt the evaluation process to specific needs.

### Steps to Create a New Evaluator

1. Create a config folder under `toolbench/tooleval/evaluators` named after your evaluator
2. Add a `config.yaml` file and an optional `template.txt` file to the folder
3. Create an evaluator class implementing the `fn_completions` function
4. Register the class using the `@register_evaluator` decorator

### Example Evaluator Class

Here is a simplified example of creating a custom evaluator:

```python
from evaluators import register_evaluator, BaseEvaluator
from typing import Dict, List

@register_evaluator
class MyEvaluator(BaseEvaluator):
    def __init__(self, config):
        super().__init__(
            fn_completions=self.fn_completions,
        )
        # Set your configuration here
    
    def fn_completions(self, query: Dict, answers: List[Dict]) -> int:
        # Implement your evaluator logic here
        # Return the index of the preferred answer
        return 0
```

Test the performance of custom evaluators using the `evaluators_comparison.py` script.

Sources: [toolbench/tooleval/README.md:142-171]()

## Leaderboard

The ToolEval framework includes a leaderboard visualization to display evaluation results. The leaderboard presents:

1. Win rates of methods compared to a baseline (typically ChatGPT-ReACT)
2. Performance on individual test subsets
3. Pass rates of different models and methods

The leaderboard is hosted on the [ToolBench website](https://openbmb.github.io/ToolBench/).

To update the leaderboard with results from a new model, submit the converted answer files to the ToolBench team or open a pull request.

```mermaid
flowchart LR
    subgraph "Leaderboard Components"
        WinRate["Win Rate Comparison"]
        SubsetPerformance["Subset Performance Radar Chart"]
        PassRateDisplay["Pass Rate Results"]
    end
    
    EvaluationResults["Evaluation Results\n(.csv format)"] --> WinRate
    EvaluationResults --> SubsetPerformance
    EvaluationResults --> PassRateDisplay
    
    WinRate --> WebDisplay["Web Visualization\n(index.html)"]
    SubsetPerformance --> WebDisplay
    PassRateDisplay --> WebDisplay
```

Sources: [toolbench/tooleval/README.md:135-137](). [docs/index.html:74-92]()

## Reliability of ToolEval

To validate the reliability of the ToolEval evaluator, the ToolBench team conducted a study comparing the automatic evaluator's judgments with human evaluations:

1. Sampled solution pairs from four different methods for 300 test instructions
2. Engaged human annotators to evaluate the pass rate and win rate
3. Found high agreement between the ChatGPT evaluator and human annotators:
   - 87.1% agreement on pass rate
   - 80.3% agreement on win rate

This high agreement demonstrates that the ToolEval framework provides reliable automatic evaluation that closely simulates human judgment.

Sources: [toolbench/tooleval/README.md:9-10](). [docs/index.html:106-107]()

## Limitations

While ToolEval provides a robust framework for evaluating tool-using models, it has some limitations:

1. It relies on language models (primarily ChatGPT) as evaluators, which may have their own biases
2. The evaluation focuses specifically on tool utilization capability, not all aspects of model performance
3. The framework is optimized for the RapidAPI tools used in ToolBench but may require adaptation for other tool ecosystems

Understanding these limitations is important when interpreting the results from ToolEval.

Sources: [docs/index.html:116-122]()

---

# Page: Pass Rate Evaluation

# Pass Rate Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [toolbench/tooleval/README.md](toolbench/tooleval/README.md)
- [toolbench/tooleval/README_ZH.md](toolbench/tooleval/README_ZH.md)
- [toolbench/tooleval/eval_pass_rate.py](toolbench/tooleval/eval_pass_rate.py)
- [toolbench/tooleval/evaluators/registered_cls/utils.py](toolbench/tooleval/evaluators/registered_cls/utils.py)
- [toolbench/tooleval/run_pass_rate.sh](toolbench/tooleval/run_pass_rate.sh)
- [toolbench/tooleval/run_preference.sh](toolbench/tooleval/run_preference.sh)

</details>



## Purpose and Scope

This document describes the Pass Rate Evaluation component of the ToolEval framework in ToolBench. Pass Rate Evaluation calculates the proportion of successfully completed instructions within a limited number of OpenAI API calls. It serves as one of the two primary metrics (the other being Preference Evaluation) used to assess the performance of tool-using language models.

For information about Preference Evaluation, see [Preference Evaluation](#6.2).

## Overview

Pass Rate Evaluation is designed to determine whether a model successfully completes a given instruction using the available tools. The evaluation process is automated using a language model (typically GPT-3.5-Turbo) as the evaluator, which assesses the model's answer against the query and available tools to determine if it passes.

```mermaid
flowchart TD
    subgraph "Pass Rate Evaluation Process"
        Query["User Query"] --> ModelAnswer["Model Answer"]
        AvailableTools["Available Tools"] --> ModelAnswer
        
        ModelAnswer --> Evaluator["Automatic Evaluator (GPT-3.5)"]
        Query --> Evaluator
        AvailableTools --> Evaluator
        
        Evaluator --> CheckHallucination["Check for Hallucination"]
        Evaluator --> CheckSolved["Check if Query is Solved"]
        Evaluator --> CheckSolvable["Check if Task is Solvable"]
        
        CheckHallucination --> PassDetermination["Pass Determination"]
        CheckSolved --> PassDetermination
        CheckSolvable --> PassDetermination
        
        PassDetermination --> MultipleEvals["Multiple Evaluations"]
        MultipleEvals --> FinalPassRate["Final Pass Rate"]
    end
```

Sources: [toolbench/tooleval/README.md:5-6](), [toolbench/tooleval/eval_pass_rate.py:52-113]()

## Key Components

The Pass Rate Evaluation system consists of several key components that work together to assess model performance:

```mermaid
classDiagram
    class EvalPassRate {
        +parse_args()
        +write_results()
        +main()
    }
    
    class AutomaticEvaluator {
        +check_has_hallucination()
        +check_is_solved()
        +check_task_solvable()
        +is_passed()
    }
    
    class AnswerStatus {
        <<enumeration>>
        +Solved
        +Unsolved
        +Uncertain
    }
    
    class TaskStatus {
        <<enumeration>>
        +Solvable
        +Unsolvable
        +Uncertain
    }
    
    class AnswerPass {
        <<enumeration>>
        +Passed
        +Failed
        +Uncertain
    }
    
    EvalPassRate --> AutomaticEvaluator : uses
    AutomaticEvaluator --> AnswerStatus : returns
    AutomaticEvaluator --> TaskStatus : returns
    AutomaticEvaluator --> AnswerPass : returns
```

Sources: [toolbench/tooleval/eval_pass_rate.py:1-13](), [toolbench/tooleval/evaluators/registered_cls/utils.py:10-26]()

## Evaluation Process

The Pass Rate Evaluation follows a systematic process to determine whether a model's answer passes:

1. **Input Preparation**: The system takes as input:
   - The user query
   - The available tools
   - The model's answer (including intermediate steps and final answer)

2. **Hallucination Check**: The evaluator checks if the model has hallucinated tools that are not available:
   ```python
   not_hallucinate = evaluator.check_has_hallucination(
       example['available_tools'],
       example['answer']
   )
   ```

3. **Solution Check**: The evaluator determines if the model has successfully solved the query:
   ```python
   is_solved, is_solved_reason = evaluator.check_is_solved(
       {
           'query': example['query'],
           'available_tools': example['available_tools'],
       },
       example['answer'],
       return_reason=True
   )
   ```

4. **Task Solvability Check**: The evaluator assesses whether the task is solvable with the available tools:
   ```python
   task_solvable, task_solvable_reason = evaluator.check_task_solvable(
       {
           'query': example['query'],
           'available_tools': example['available_tools'],
       },
       has_been_solved=is_solved_flag,
       return_reason=True
   )
   ```

5. **Pass Determination**: Based on the above checks, the evaluator decides if the answer passes:
   ```python
   is_passed = evaluator.is_passed(
       {
           'query': example['query'],
           'available_tools': example['available_tools'],
       },
       example['answer'],
       answer_status=is_solved,
       task_status=task_solvable
   )
   ```

6. **Multiple Evaluations**: Each query is evaluated multiple times to improve reliability.

7. **Final Pass Rate Calculation**: The system calculates the final pass rate as the proportion of queries that pass more than they fail.

Sources: [toolbench/tooleval/eval_pass_rate.py:54-113](), [toolbench/tooleval/eval_pass_rate.py:171-176]()

## Data Flow and Architecture

The following diagram illustrates the data flow through the Pass Rate Evaluation system:

```mermaid
flowchart LR
    subgraph "Input Data"
        TestSets["Test Sets"] --> ConvertedAnswers["Converted Answers"]
        TestIDs["Test IDs"] --> EvalProcess
    end
    
    subgraph "Evaluation Process" as EvalProcess
        ConvertedAnswers --> ThreadPool["Thread Pool Executor"]
        ThreadPool --> ComputePassRate["compute_pass_rate()"]
        
        ComputePassRate --> CheckHallucination["check_has_hallucination()"]
        ComputePassRate --> CheckSolved["check_is_solved()"]
        ComputePassRate --> CheckSolvable["check_task_solvable()"]
        ComputePassRate --> IsPassed["is_passed()"]
        
        CheckHallucination --> ResultCollector["Result Collection"]
        CheckSolved --> ResultCollector
        CheckSolvable --> ResultCollector
        IsPassed --> ResultCollector
    end
    
    subgraph "Output"
        ResultCollector --> JSONOutput["JSON Results"]
        ResultCollector --> CSVOutput["CSV Results"]
        ResultCollector --> PassRateCalculation["Pass Rate Calculation"]
    end
```

Sources: [toolbench/tooleval/eval_pass_rate.py:127-176]()

## Usage

### Command-Line Arguments

The Pass Rate Evaluation script (`eval_pass_rate.py`) accepts the following command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--converted_answer_path` | Path to converted answer files | Required |
| `--save_path` | Path to save results | Required |
| `--reference_model` | Model to evaluate | Required |
| `--test_ids` | Path to test IDs | Required |
| `--evaluator` | Evaluator to use | `tooleval_gpt-3.5-turbo_default` |
| `--max_eval_threads` | Maximum number of evaluation threads | 30 |
| `--evaluate_times` | Number of evaluations per solution | 4 |

Sources: [toolbench/tooleval/eval_pass_rate.py:14-23](), [toolbench/tooleval/run_pass_rate.sh:1-12]()

### Example Usage

To run Pass Rate Evaluation, use the following command:

```bash
export CONVERTED_ANSWER_PATH=../../data/reproduction_data/model_predictions_converted/
export SAVE_PATH=pass_rate_results
export CANDIDATE_MODEL=chatgpt_cot
export API_POOL_FILE=path/to/your/openai_key_json_file.json

python eval_pass_rate.py \
    --converted_answer_path ${CONVERTED_ANSWER_PATH} \
    --save_path ${SAVE_PATH} \
    --reference_model ${CANDIDATE_MODEL} \
    --test_ids ../../data/test_ids/ \
    --max_eval_threads 20 \
    --evaluate_times 4
```

Sources: [toolbench/tooleval/run_pass_rate.sh:1-12](), [toolbench/tooleval/README.md:68-89]()

### Data Preparation

Before running Pass Rate Evaluation, you need to prepare your data in the correct format:

1. Organize your model predictions under a directory named after your model and method (e.g., `chatgpt_cot`).
2. For each test subset (G1_instruction, G1_category, G1_tool, G2_category, G2_instruction, G3_instruction), create a subdirectory.
3. Place your model predictions in these subdirectories.
4. Run the `convert_to_answer_format.py` script to preprocess the predictions.

The final structure should look like:
```
├── /chatgpt_cot/
│  ├── /G1_instruction/
│  │  ├── /10160_CoT@1.json
│  │  └── ...
│  ├── /G1_tool/
│  │  ├── /10221_CoT@1.json
│  │  └── ...
│  ├── ...
```

Sources: [toolbench/tooleval/README.md:20-34]()

## Output and Interpretation

### Output Files

The Pass Rate Evaluation script produces two types of output files:

1. **JSON Results**: Contains detailed information about each evaluation, including:
   - The number of passes and failures for each query
   - Query details
   - Tool names
   - Answer steps
   - Reasons for the evaluation decision

2. **CSV Results**: A tabular representation of the results with the following columns:
   - query
   - solvable
   - available_tools
   - model_intermediate_steps
   - model_final_step
   - model
   - query_id
   - is_solved
   - pass_rate_label
   - reason
   - not_hallucinate

Sources: [toolbench/tooleval/eval_pass_rate.py:25-47](), [toolbench/tooleval/eval_pass_rate.py:167-170]()

### Pass Rate Calculation

The final pass rate is calculated as the proportion of queries that pass more than they fail:

```python
pass_rate = 0
for query_id in label_cnt:
    if label_cnt[query_id]["failed"] <= label_cnt[query_id]["passed"]:
        pass_rate += 1
pass_rate /= len(label_cnt)
```

If there's a tie (equal number of passes and failures), a random decision is made.

Sources: [toolbench/tooleval/eval_pass_rate.py:171-176]()

## Integration with ToolEval Framework

Pass Rate Evaluation is one of the two primary evaluation metrics in the ToolEval framework, alongside Preference Evaluation:

```mermaid
flowchart TD
    subgraph "ToolEval Framework"
        ModelPredictions["Model Predictions"] --> DataPreparation["Data Preparation"]
        DataPreparation --> PassRateEval["Pass Rate Evaluation"]
        DataPreparation --> PreferenceEval["Preference Evaluation"]
        
        PassRateEval --> Results["Evaluation Results"]
        PreferenceEval --> Results
        
        Results --> Leaderboard["ToolEval Leaderboard"]
    end
    
    subgraph "Pass Rate Components"
        PassRateEval --> EvalProcess["Evaluation Process"]
        EvalProcess --> AutoEval["Automatic Evaluator"]
        AutoEval --> TaskSolvability["Task Solvability Check"]
        AutoEval --> AnswerCorrectness["Answer Correctness Check"]
        AutoEval --> HallucinationCheck["Hallucination Check"]
    end
```

Sources: [toolbench/tooleval/README.md:5-10]()

## Reliability and Validation

According to the ToolBench documentation, the GPT-3.5-Turbo-based evaluator shows high agreement with human annotators:

- **87.1%** agreement in pass rate
- **80.3%** agreement in win rate

This validation was performed by comparing automatic evaluations with human annotations on 300 test instructions across different methods (ChatGPT+ReACT, ChatGPT+DFSDT, ToolLLaMA+DFSDT, and GPT4+DFSDT).

Sources: [toolbench/tooleval/README.md:9-10]()

---

# Page: Preference Evaluation

# Preference Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [toolbench/tooleval/README.md](toolbench/tooleval/README.md)
- [toolbench/tooleval/README_ZH.md](toolbench/tooleval/README_ZH.md)
- [toolbench/tooleval/evaluators/registered_cls/base.py](toolbench/tooleval/evaluators/registered_cls/base.py)
- [toolbench/tooleval/evaluators/registered_cls/tooleval.py](toolbench/tooleval/evaluators/registered_cls/tooleval.py)
- [toolbench/tooleval/evaluators/registered_cls/utils.py](toolbench/tooleval/evaluators/registered_cls/utils.py)

</details>



## Purpose and Scope

This document describes the Preference Evaluation component of the ToolEval framework within ToolBench. Preference Evaluation is designed to compare tool-using capabilities between different models by measuring which model's solution is preferred when solving the same task. Unlike Pass Rate Evaluation which provides a binary assessment (see [Pass Rate Evaluation](#6.1)), Preference Evaluation captures more nuanced differences in solution quality through comparative evaluation.

The system compares pairs of answers from different models for the same instruction and determines which one is better according to predefined criteria. The result is expressed as a Win Rate - the percentage of times a model's answers are preferred over a reference model.

Sources: [toolbench/tooleval/README.md:6-10]()

## Overview of Preference Evaluation

```mermaid
flowchart TD
    subgraph "Preference Evaluation System"
        direction TB
        Query["Task Query"] --> ModelA["Model A (Reference)"]
        Query --> ModelB["Model B (Candidate)"]
        ModelA --> PredictionA["Answer A"]
        ModelB --> PredictionB["Answer B"]
        PredictionA --> Evaluator["OpenAI Evaluator"]
        PredictionB --> Evaluator
        Evaluator --> Results["Preference Result (0 or 1)"]
        Results --> Aggregator["Result Aggregator"]
        Aggregator --> WinRate["Win Rate Calculation"]
    end
```

Preference Evaluation compares pairs of tool-using solutions to determine which performs better according to several criteria, including:

1. Success in solving the original query
2. Efficiency in terms of number of steps
3. Appropriate tool usage
4. Quality of the final answer

The evaluation is performed multiple times (typically 4 runs) for each task to ensure reliability, with the final win rate calculated across all tasks and evaluation runs.

Sources: [toolbench/tooleval/README.md:7](), [toolbench/tooleval/README.md:86-112]()

## Key Components and Implementation

### Evaluator Architecture

```mermaid
classDiagram
    class BaseEvaluator {
        +fn_completions
        +annotate_preference()
    }
    class ToolEvalEvaluator {
        +eval_config
        +template
    }
    class OpenAIEvaluator {
        +opr: OpenaiPoolRequest
        +conversation_template
        +openai_completions()
    }
    class OpenAINormalizedEvaluator {
        +opr: OpenaiPoolRequest
        +functions
        +function_call()
        +select_best_final_answer()
        +check_solve_query()
        +compare_answer_details()
        +normalized_openai_completions()
    }
    
    BaseEvaluator <|-- ToolEvalEvaluator
    ToolEvalEvaluator <|-- OpenAIEvaluator
    ToolEvalEvaluator <|-- OpenAINormalizedEvaluator
```

The Preference Evaluation system is built around a hierarchy of evaluator classes, each with specific responsibilities:

1. **BaseEvaluator**: Defines the fundamental interface for all evaluators
2. **ToolEvalEvaluator**: Adds configuration and template management functionality
3. **OpenAIEvaluator**: Implements evaluation using direct API calls to OpenAI
4. **OpenAINormalizedEvaluator**: Implements a normalized evaluation approach with complex decision logic

Sources: [toolbench/tooleval/evaluators/registered_cls/base.py:20-124](), [toolbench/tooleval/evaluators/registered_cls/tooleval.py:15-49](), [toolbench/tooleval/evaluators/registered_cls/tooleval.py:49-196]()

### Decision Logic

The core decision-making process in the normalized evaluator follows this algorithm:

```mermaid
flowchart TD
    Start["Start Evaluation"] --> CheckEmpty["Check if answers are empty"]
    CheckEmpty --> |"All non-empty"| CheckSolved["Check if answers solve query"]
    CheckEmpty --> |"All empty"| CompareDetails["Compare answer details"]
    CheckEmpty --> |"Mixed"| ChooseNonEmpty["Choose a non-empty answer"]
    
    CheckSolved --> |"All solve query"| SelectShortest["Select answer with shortest steps"]
    CheckSolved --> |"All fail"| CompareDetails
    CheckSolved --> |"Mixed"| ChooseSolved["Choose an answer that solves query"]
    
    SelectShortest --> |"Multiple with same steps"| CompareFinalAnswers["Compare final answers"]
    SelectShortest --> |"One shortest"| Return["Return preference"]
    
    CompareFinalAnswers --> Return
    CompareDetails --> Return
    ChooseNonEmpty --> Return
    ChooseSolved --> Return
```

The evaluator uses several criteria to determine which answer is better:

1. Non-empty answers are preferred over empty ones
2. Answers that solve the query are preferred over those that don't
3. Among successful answers, those with fewer steps are preferred
4. When comparing answers with the same number of steps, a more detailed analysis of the final answer quality is performed
5. When comparing failed answers, the evaluator analyzes the tool usage, number of steps, and reasoning process

Sources: [toolbench/tooleval/evaluators/registered_cls/tooleval.py:149-196]()

## Configuration and API Integration

### OpenAI API Integration

The evaluator interfaces with OpenAI's API using a request pool mechanism that manages multiple API keys for load balancing and reliability. This is implemented through the `OpenaiPoolRequest` class which:

1. Loads API keys from a configuration file
2. Rotates through available keys for each request
3. Handles API call formatting and response parsing

The system supports customizing various API parameters, including model selection, temperature, and other completion parameters through the configuration files.

Sources: [toolbench/tooleval/evaluators/registered_cls/utils.py:29-60]()

### Multi-sampling for Reliability

To improve evaluation reliability, the system supports multi-sampling through the `annotate_preference` method:

1. The same pair of answers is evaluated multiple times (default is 4)
2. The order of answers is shuffled in each evaluation to prevent positional bias
3. Results are aggregated to produce a final preference decision

This approach significantly improves the correlation with human judgment, achieving an 80.3% agreement rate.

Sources: [toolbench/tooleval/evaluators/registered_cls/base.py:41-101](), [toolbench/tooleval/README.md:9-10]()

## Usage Guide

### Data Preparation

To use Preference Evaluation, prepare model predictions in the required format:

```json
[
    {
        "method": "method name",
        "total_steps": 10,
        "final_answer": "final answer from the method",
        "answer_details": [{
            "role": "node role (system, user, assistant, tool)",
            "message": "message for the node",
            "next": [
                {
                    "role": "...",
                    "message": "...",
                    "next": [...]
                }
            ]
        }]
    }
]
```

Each model's predictions need to be preprocessed using the `convert_to_answer_format.py` script.

Sources: [toolbench/tooleval/README.md:21-52](), [toolbench/tooleval/README.md:109-139]()

### Running Evaluation

The evaluation process is executed with the `eval_preference.py` script:

```bash
python eval_preference.py \
    --converted_answer_path ${CONVERTED_ANSWER_PATH} \
    --reference_model ${REFERENCE_MODEL} \
    --output_model ${CANDIDATE_MODEL} \
    --test_ids ../../data/test_ids/ \
    --save_path ${SAVE_PATH} \
    --pass_rate_result_path ${PASS_TARE_PATH} \
    --max_eval_threads 20 \
    --use_pass_rate true \
    --evaluate_times 4
```

Key parameters include:
- `reference_model`: The baseline model for comparison
- `output_model`: The candidate model being evaluated
- `pass_rate_result_path`: Path to pass rate results (required before running preference evaluation)
- `evaluate_times`: Number of evaluation runs per comparison (default: 4)
- `max_eval_threads`: Number of parallel evaluation threads

Sources: [toolbench/tooleval/README.md:86-105]()

## Integration with ToolBench

```mermaid
flowchart TD
    subgraph "ToolBench Framework"
        direction LR
        Training["Training Infrastructure"] --> ToolLLM["ToolLLaMA Models"]
        ToolLLM --> InferencePipeline["Inference Pipeline"]
        InferencePipeline --> ModelPredictions["Model Predictions"]
        
        ModelPredictions --> PassRate["Pass Rate Evaluation"]
        ModelPredictions --> PreferenceEval["Preference Evaluation"]
        
        PassRate --> Results["Evaluation Results"]
        PreferenceEval --> Results
        
        Results --> Leaderboard["Leaderboard"]
    end
```

Preference Evaluation is a critical component of the ToolEval framework within ToolBench:

1. It works alongside Pass Rate Evaluation to provide comprehensive assessment of tool-using models
2. It receives model predictions from the Inference Pipeline
3. It requires Pass Rate results as input to filter which examples to compare
4. Its results feed into the Leaderboard visualization for model comparison

The combination of Pass Rate (success/failure) and Win Rate (comparative quality) provides a nuanced picture of model performance in tool-using tasks.

Sources: [toolbench/tooleval/README.md:5-10](), [toolbench/tooleval/README.md:136-137]()

## Creating New Evaluators

The system is designed to be extensible, allowing the creation of custom evaluators:

1. Create a configuration folder under `toolbench/tooleval/evaluators` with `config.yaml` and optional `template.txt`
2. Implement a new evaluator class that inherits from `BaseEvaluator` or `ToolEvalEvaluator`
3. Register the evaluator using the `@register_evaluator` decorator
4. Implement the required `fn_completions` method that returns the index of the preferred answer

This extensibility allows for experimenting with different evaluation criteria and models.

Sources: [toolbench/tooleval/README.md:142-173]()

## Performance and Reliability

The ChatGPT-based preference evaluator demonstrates high agreement (80.3%) with human annotators, making it a reliable proxy for human evaluation. This was validated by comparing evaluator judgments with human annotations on 300 test instructions across multiple methods.

For optimal reliability, the system:
1. Evaluates each comparison multiple times (typically 4)
2. Randomizes the order of answers to prevent positional bias
3. Uses a normalized comparison approach that considers multiple factors
4. Applies clear criteria for evaluating tool usage and solution efficiency

Sources: [toolbench/tooleval/README.md:9-10]()

---

# Page: Evaluation Data Formats

# Evaluation Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [toolbench/tooleval/convert_answers.py](toolbench/tooleval/convert_answers.py)
- [toolbench/tooleval/convert_to_answer_format.py](toolbench/tooleval/convert_to_answer_format.py)
- [toolbench/tooleval/evaluation/dataclass.py](toolbench/tooleval/evaluation/dataclass.py)
- [toolbench/tooleval/evaluators/__init__.py](toolbench/tooleval/evaluators/__init__.py)
- [toolbench/tooleval/evaluators/registered_cls/__init__.py](toolbench/tooleval/evaluators/registered_cls/__init__.py)

</details>



This document describes the standardized data formats used in the ToolEval framework for evaluating tool-using large language models. It covers the core data structures for representing tools, questions, execution traces, and how they are converted between different formats for evaluation. For information about the evaluation processes themselves, see [Pass Rate Evaluation](#6.1) and [Preference Evaluation](#6.2).

## Core Data Structures

ToolEval uses several Pydantic data models to represent the different components of tool-based evaluations.

```mermaid
classDiagram
    class "Tool" {
        +str tid
        +str name
        +str description
        +Parameters parameters
    }
    
    class "Parameters" {
        +List[str] required
        +List[str] optional
        +str type_
        +Dict[str,Properties] properties
    }
    
    class "Properties" {
        +str type_
        +List[str] enum
        +str description
        +Any example_value
    }
    
    class "Question" {
        +str qid
        +str query
        +List[Tool] available_tools
    }
    
    class "ExecutionNode" {
        +GID node_id
        +Any role
        +Any message
        +int in_degree
        +int out_degree
    }
    
    class "DirectedEdge" {
        +GID edge_id
    }
    
    class "ExecutionGraph" {
        +GID init_node
        +Dict[GID,ExecutionNode] nodes
        +Dict[GID,Dict[GID,DirectedEdge]] edges
        +convert_to_dict()
        +reduce_graph_to_sequence()
        +draw()
    }
    
    Tool --> Parameters
    Parameters --> Properties
    Question --> Tool
    ExecutionGraph --> ExecutionNode
    ExecutionGraph --> DirectedEdge
```

Sources: [toolbench/tooleval/evaluation/dataclass.py:10-172]()

### Tool

The `Tool` class represents a tool with its metadata and parameters. It includes:

- `tid`: Unique tool identifier
- `name`: Human-readable tool name
- `description`: Detailed description of the tool's functionality
- `parameters`: A nested structure defining the tool's parameters

Sources: [toolbench/tooleval/evaluation/dataclass.py:10-25]()

### Question

The `Question` class represents an evaluation query with:

- `qid`: Unique question identifier
- `query`: The actual question text
- `available_tools`: List of tools available to answer this question

Sources: [toolbench/tooleval/evaluation/dataclass.py:28-31]()

### Execution Graph

The `ExecutionGraph` class is the core representation for model responses. It captures the sequence of steps a model takes to solve a problem using tools:

- `init_node`: The starting node of the graph
- `nodes`: Dictionary mapping node IDs to `ExecutionNode` objects
- `edges`: Connections between nodes, representing the execution flow

This structure enables representation of both sequential (chain-of-thought) and tree-based (depth-first search) reasoning approaches.

Sources: [toolbench/tooleval/evaluation/dataclass.py:65-172]()

### Execution Node

Each `ExecutionNode` represents a step in the execution process:

- `node_id`: A globally unique identifier
- `role`: Can be "system", "user", "assistant", or "tool"
- `message`: Content of the node, which varies based on role
- `in_degree`/`out_degree`: Graph connectivity properties

Sources: [toolbench/tooleval/evaluation/dataclass.py:39-53]()

## Evaluation Data Flow

The evaluation process involves converting model responses into standardized formats for consistent comparison.

```mermaid
flowchart TD
    subgraph "Input Data"
        A["Raw Model Responses"] -->|"Different formats"| B["CoT Format"]
        A -->|"Different formats"| C["DFS Format"]
    end
    
    subgraph "Conversion Process"
        B --> D["process_valid_data()"]
        C --> E["process_invalid_data()"]
    end
    
    subgraph "Standardized Format"
        D --> F["ExecutionGraph"]
        E --> F
        F -->|"convert_to_dict()"| G["Answer JSON"]
    end
    
    subgraph "Evaluation"
        G --> H["Pass Rate Evaluator"]
        G --> I["Preference Evaluator"]
    end
```

Sources: [toolbench/tooleval/convert_to_answer_format.py:27-173]()

### Input Format Processing

The system handles two main types of input data:

1. **Valid Data**: Structured responses following the expected format
2. **Invalid Data**: Responses that need additional processing, with method-specific handling:
   - CoT (Chain of Thought): Processes sequential reasoning steps
   - DFS (Depth-First Search): Processes tree-structured exploration

Both are converted to a standardized `ExecutionGraph` representation.

Sources: [toolbench/tooleval/convert_to_answer_format.py:27-73](), [toolbench/tooleval/convert_to_answer_format.py:74-173]()

## Standardized Answer Format

The final evaluation format is a JSON structure with the following components:

```mermaid
graph TD
    subgraph "Answer JSON Structure"
        A["Answer Dictionary"] --> B["query: string"]
        A --> C["available_tools: Tool[]"]
        A --> D["answer: object"]
        D --> E["method: string"]
        D --> F["total_steps: number"]
        D --> G["final_answer: string"]
        D --> H["answer_details: object[]"]
        H --> I["role: string"]
        H --> J["message: any"]
        H --> K["next: object[]"]
    end
```

Sources: [toolbench/tooleval/convert_to_answer_format.py:64-73]()

### Answer Dictionary Fields

The standardized answer format contains:

| Field | Type | Description |
|-------|------|-------------|
| `query` | string | The original question text |
| `available_tools` | array | List of tools available for answering |
| `answer.method` | string | Method used (e.g., "CoT", "DFS") |
| `answer.total_steps` | number | Total steps in the execution |
| `answer.final_answer` | string | The final answer text |
| `answer.answer_details` | array | Structured representation of execution steps |

Each element in `answer_details` is a node in the execution trace with:

- `role`: Identifies the actor (system, user, assistant, tool)
- `message`: Content of the node, varies by role
- `next`: Array of subsequent nodes in the execution

Sources: [toolbench/tooleval/convert_to_answer_format.py:64-73](), [toolbench/tooleval/evaluation/dataclass.py:70-92]()

## Conversion Utilities

Two main functions handle the conversion process:

1. `process_valid_data`: Converts structured responses directly to the standardized format
2. `process_invalid_data`: Handles unstructured responses with specific logic for different methods:

```mermaid
flowchart LR
    subgraph "Valid Data Processing"
        A["Conversation"] --> B["Extract Messages"]
        B --> C["Create ExecutionGraph"]
        C --> D["Reduce to Sequence"]
        D --> E["Convert to JSON"]
    end
    
    subgraph "Invalid Data Processing"
        F["Method-specific Data"] --> G["Method Detection"]
        G --> H["CoT Processing"]
        G --> I["DFS Processing"]
        H --> J["Create ExecutionGraph"]
        I --> J
        J --> K["Reduce to Sequence"]
        K --> L["Convert to JSON"]
    end
```

Sources: [toolbench/tooleval/convert_to_answer_format.py:27-173]()

### CoT vs DFS Processing

The system handles different reasoning approaches distinctly:

- **CoT (Chain of Thought)**: Processes linear sequences of thought-action pairs
- **DFS (Depth-First Search)**: Processes tree-structured exploration with branching paths

Both are ultimately converted to a sequential representation for standardized evaluation.

Sources: [toolbench/tooleval/convert_to_answer_format.py:80-104](), [toolbench/tooleval/convert_to_answer_format.py:106-161]()

## Data Conversion Process

The complete data conversion workflow typically follows these steps:

```mermaid
flowchart TD
    A["Raw Model Output Files"] --> B["convert_answers.py"]
    B --> C["Process by Method Type"]
    C --> D["process_valid_data()"]
    C --> E["process_invalid_data()"]
    D --> F["Standardized Answer JSON"]
    E --> F
    F --> G["Evaluators"]
```

This process ensures that all model outputs, regardless of their original format, are converted to a consistent representation for fair and reliable evaluation.

Sources: [toolbench/tooleval/convert_answers.py:1-34]()

---

# Page: Leaderboard and Results

# Leaderboard and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/.DS_Store](assets/.DS_Store)
- [assets/instructiongeneration.png](assets/instructiongeneration.png)
- [assets/performance.png](assets/performance.png)
- [docs/index.html](docs/index.html)
- [toolbench/tooleval/automatic_eval_sample.py](toolbench/tooleval/automatic_eval_sample.py)
- [toolbench/tooleval/eval_and_update_leaderboard.py](toolbench/tooleval/eval_and_update_leaderboard.py)

</details>



This document describes the ToolEval leaderboard system in ToolBench, which tracks the performance of different methods in tool-augmented language models. It covers how the leaderboard works, how evaluations are conducted, and how results are presented. For information about the underlying evaluation metrics and methodology, see [Tool Evaluation (ToolEval)](#6) and [Pass Rate Evaluation](#6.1).

## Overview of ToolEval Leaderboard

The ToolEval leaderboard provides a standardized way to compare different methods for tool-augmented language models. The leaderboard displays performance metrics, particularly win rates (preference evaluation) against a baseline method, allowing researchers to see how their approaches stack up against state-of-the-art methods.

```mermaid
flowchart TD
    subgraph "ToolEval Leaderboard System"
        A["Method Results"]
        B["Evaluation Process"]
        C["Leaderboard Generation"]
        D["Web Visualization"]
        
        A --> B
        B --> C
        C --> D
    end
    
    A --> |"JSON format\nSolutions by model"| B
    B --> |"Compute win rates\nagainst baseline"| C
    C --> |"CSV format\nMethod rankings"| D
    D --> |"Bar & Radar charts"| E["User Interface"]
```

Sources: [docs/index.html:1-131](), [toolbench/tooleval/eval_and_update_leaderboard.py:1-170]()

## Evaluation Data Structure

The ToolEval leaderboard evaluates methods on different subsets of test data, each designed to test different aspects of tool-use capabilities.

```mermaid
flowchart TD
    subgraph "Evaluation Datasets"
        A["Evaluation Set"]
        B["Single-Tool Subsets"]
        C["Multi-Tool Subsets"]
        
        A --> B
        A --> C
        
        B --> B1["G1_tool\n(Unseen tools from\nseen categories)"]
        B --> B2["G1_category\n(Unseen tools from\nunseen categories)"]
        B --> B3["G1_instruction\n(Instruction\ngeneralization)"]
        
        C --> C1["G2_category\n(Intra-category\nmulti-tool with\nunseen categories)"]
        C --> C2["G2_instruction\n(Intra-category\nmulti-tool instruction\ngeneralization)"]
        C --> C3["G3_instruction\n(Intra-collection\nmulti-tool instruction\ngeneralization)"]
    end
```

Sources: [toolbench/tooleval/eval_and_update_leaderboard.py:1-21]()

## Leaderboard Computation Process

The leaderboard is computed by evaluating a method's output against a reference method (typically ChatGPT-ReACT). The evaluation process involves the following steps:

1. Load the method's results for each evaluation subset
2. Compare the method's answers with the reference method's answers using an automatic evaluator
3. Calculate win rates for each subset and overall
4. Update the leaderboard CSV file

```mermaid
sequenceDiagram
    participant User
    participant EvalScript as "eval_and_update_leaderboard.py"
    participant RefResults as "Reference Method Results"
    participant Evaluator as "Automatic Evaluator"
    participant Leaderboard as "Leaderboard CSV"
    
    User->>EvalScript: Run with method results
    EvalScript->>RefResults: Load reference answers
    EvalScript->>Evaluator: Initialize evaluators
    
    loop For each subset
        EvalScript->>Evaluator: Compare answers
        Evaluator->>EvalScript: Return preferences
        EvalScript->>EvalScript: Calculate win rates
    end
    
    EvalScript->>Leaderboard: Update with new results
    EvalScript->>User: Display updated leaderboard
```

Sources: [toolbench/tooleval/eval_and_update_leaderboard.py:51-169]()

## Leaderboard Metrics and Interpretation

The ToolEval leaderboard primarily tracks two key metrics:

1. **Win Rate**: The percentage of times the method's answer is preferred over the baseline method (typically ChatGPT-ReACT).
2. **Standard Error**: The standard deviation of the win rate divided by the square root of the sample size, indicating the statistical reliability of the win rate.

The leaderboard displays these metrics for each evaluation subset and overall, allowing for detailed analysis of a method's strengths and weaknesses.

| Metric | Description | Interpretation |
|--------|-------------|----------------|
| Win Rate | Percentage of wins against baseline | Higher is better |
| StdError | Statistical reliability measure | Lower indicates more reliable results |
| G1_tool_WinRate | Win rate on unseen tools from seen categories | Tests tool generalization |
| G1_category_WinRate | Win rate on unseen tools from unseen categories | Tests category generalization |
| G1_instruction_WinRate | Win rate on single-tool instruction generalization | Tests instruction understanding |
| G2_category_WinRate | Win rate on intra-category multi-tool with unseen categories | Tests complex tool use |
| G2_instruction_WinRate | Win rate on intra-category multi-tool instruction | Tests complex instruction understanding |
| G3_instruction_WinRate | Win rate on intra-collection multi-tool instruction | Tests handling diverse tool collections |

Sources: [docs/index.html:76-93](), [toolbench/tooleval/eval_and_update_leaderboard.py:160-165]()

## Web-Based Visualization

The ToolEval leaderboard is visualized through a web interface that includes two main components:

1. **Bar Chart**: Shows the overall win rate of each method compared to the baseline.
2. **Radar Chart**: Displays win rates across different evaluation subsets, providing a more detailed view of each method's performance profile.

```mermaid
flowchart LR
    subgraph "Leaderboard Web Interface"
        A["Leaderboard CSV"] --> B["JavaScript Processing"]
        B --> C["Chart.js Visualization"]
        C --> D1["Bar Chart\n(Overall Win Rate)"]
        C --> D2["Radar Chart\n(Subset Win Rates)"]
    end
    
    E["User"] --> |"Select baseline"| B
    D1 --> |"Display"| E
    D2 --> |"Display"| E
```

Sources: [docs/index.html:74-93](), [docs/index.html:126-307]()

## Adding a New Method to the Leaderboard

To add a new method to the leaderboard, you need to:

1. Generate method outputs for the evaluation sets
2. Run the evaluation script to compute win rates against the baseline
3. The script will automatically update the leaderboard CSV file

An example implementation is provided in `automatic_eval_sample.py` which includes:
- A sample method class that implements the required interface
- Code to run the method on the evaluation set
- Evaluation against a reference method
- Computation of win rates

Sources: [toolbench/tooleval/automatic_eval_sample.py:1-132](), [toolbench/tooleval/eval_and_update_leaderboard.py:86-94]()

## Implementation Details

### Leaderboard File Structure

The leaderboard data is stored in CSV files with the naming convention:

```
leaderboard###<evalset>###<evaluator>###<ref_method>.csv
```

For example: `leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv`

This indicates:
- The evaluation set used (`default_evalset`)
- The evaluator used (`tooleval_gpt-3.5-turbo_normalized`)
- The reference method (`ChatGPT-DFSDT`)

Sources: [toolbench/tooleval/eval_and_update_leaderboard.py:58-59](), [docs/index.html:129-131]()

### Evaluation Logic Flow

The core of the evaluation process is the calculation of preferences between method answers:

```mermaid
flowchart TD
    A["Start Evaluation"] --> B["Load Method Results"]
    B --> C["Load Reference Results"]
    C --> D["Initialize Evaluators"]
    D --> E["For Each Query in Dataset"]
    E --> F["Compare Method Answer\nwith Reference Answer"]
    F --> G["Record Preference"]
    G --> H{More Queries?}
    H --> |Yes| E
    H --> |No| I["Calculate Win Rates"]
    I --> J["Update Leaderboard"]
```

The evaluation script uses multiple threads to speed up the evaluation process, with each thread handling a different query.

Sources: [toolbench/tooleval/eval_and_update_leaderboard.py:110-117](), [toolbench/tooleval/eval_and_update_leaderboard.py:140-157]()

## Leaderboard Web Interface Components

The leaderboard web interface consists of the following key components:

1. **Baseline Selection**: Dropdown to select the baseline method for comparison
2. **Win Rate Bar Chart**: Shows the win rate of methods against the selected baseline
3. **Radar Chart for Subset Analysis**: Shows win rates across different evaluation subsets
4. **Documentation Section**: Provides information about ToolEval, its reliability, and limitations

The interface uses Chart.js for visualization and PapaParse for CSV parsing.

Sources: [docs/index.html:74-93](), [docs/index.html:95-124]()

## Reliability and Limitations

As noted in the documentation section of the web interface, the ToolEval leaderboard has been validated through human evaluation:

- The automatic evaluator shows 87.1% agreement with human annotators on pass rate
- It shows 80.3% agreement with human annotators on win rate

However, there are limitations to keep in mind:

- ToolEval only evaluates the ability to utilize tools to solve problems, not comprehensive model abilities
- The automatic evaluators may be wrong in certain circumstances

Sources: [docs/index.html:95-124]()

## Conclusion

The ToolEval leaderboard provides a standardized way to compare different methods for tool-augmented language models. By calculating win rates against a baseline method across various evaluation subsets, it offers a detailed view of each method's performance. The web interface makes it easy to visualize and compare results, while the evaluation scripts allow for adding new methods to the leaderboard.

For more details on how evaluations are performed, see [Preference Evaluation](#6.2) and [Evaluation Data Formats](#6.3).

---

# Page: API Retrieval System

# API Retrieval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [toolbench/retrieval/api_evaluator.py](toolbench/retrieval/api_evaluator.py)
- [toolbench/retrieval/inference_example.py](toolbench/retrieval/inference_example.py)
- [toolbench/retrieval/train.py](toolbench/retrieval/train.py)

</details>



## Purpose and Scope

The API Retrieval System is a critical component of ToolBench's open-domain capabilities. It enables the inference pipeline to automatically identify and select the most relevant APIs from a large corpus when handling user queries without explicit tool specifications. For information about how the retrieval system integrates with open-domain inference, see [Open-Domain Inference](#5.2).

This document explains the architecture, components, and workflow of the API retrieval system, including the model training process, retrieval mechanism, and evaluation framework.

## System Overview

The API Retrieval System uses dense retrieval techniques based on sentence transformers to identify the most relevant APIs for a given user query. The system embeds both queries and API descriptions in the same semantic space, allowing for efficient similarity-based retrieval.

```mermaid
flowchart TD
    subgraph "API Retrieval System"
        direction LR
        UserQuery["User Query"] --> EmbeddingModel["SentenceTransformer Model"]
        APIsCorpus["APIs Corpus"] --> EmbeddingModel
        EmbeddingModel --> CosineSimilarity["Similarity Computation"]
        CosineSimilarity --> TopKRetrieval["Top-K APIs Retrieval"]
        TopKRetrieval --> RankedAPIs["Ranked Relevant APIs"]
    end
    
    RankedAPIs --> QAPipeline["QA Pipeline"]
    QAPipeline --> ToolExecutor["Tool Executor"]
    ToolExecutor --> ToolResponse["Tool Response"]
```

Sources: [toolbench/retrieval/inference_example.py:40-53](), [toolbench/retrieval/api_evaluator.py:142-184]()

## Architecture Components

### Embedding Model

The core of the retrieval system is a neural embedding model based on the SentenceTransformer framework. This model transforms natural language queries and API descriptions into dense vector representations that capture semantic meaning.

```mermaid
flowchart LR
    subgraph "SentenceTransformer Architecture"
        direction TB
        Input["Input Text"] --> Transformer["Transformer Model"]
        Transformer --> Pooling["Pooling Layer"]
        Pooling --> Embedding["Dense Embedding Vector"]
    end
```

Sources: [toolbench/retrieval/train.py:66-69]()

Key characteristics:
- Built on pretrained transformer models (specified by `model_name` parameter)
- Configured with customizable maximum sequence length
- Produces fixed-size embeddings regardless of input text length
- Optimized for sentence-level semantic similarity

### API Corpus

The system maintains a corpus of API descriptions that includes:
- Tool name
- API name
- Detailed API description
- Parameter information

This corpus is processed and embedded to create a searchable index of available tools.

Sources: [toolbench/retrieval/train.py:76-77](), [toolbench/retrieval/inference_example.py:27-32]()

### Retrieval Mechanism

The retrieval process works by:
1. Encoding the user query into an embedding vector
2. Computing similarity scores between the query embedding and all API embeddings
3. Ranking APIs by similarity score
4. Returning the top-K most relevant APIs

```mermaid
sequenceDiagram
    participant User as "User"
    participant Pipeline as "QA Pipeline"
    participant Retriever as "API Retriever"
    participant Model as "SentenceTransformer"
    participant Corpus as "API Corpus"
    
    User->>Pipeline: Submit query
    Pipeline->>Retriever: Request relevant APIs
    Retriever->>Model: Encode query
    Model-->>Retriever: Query embedding
    Retriever->>Corpus: Fetch corpus embeddings
    Corpus-->>Retriever: Return API embeddings
    Retriever->>Retriever: Compute cosine similarity
    Retriever->>Retriever: Rank by similarity
    Retriever-->>Pipeline: Return top-K APIs
    Pipeline-->>User: Process with relevant APIs
```

Sources: [toolbench/retrieval/inference_example.py:40-54](), [toolbench/retrieval/api_evaluator.py:142-196]()

## Training Process

The retrieval model is trained using a contrastive learning approach with the Multiple Negatives Ranking Loss function. This training process helps the model learn to place semantically similar queries and APIs closer in the embedding space.

```mermaid
flowchart TD
    subgraph "Training Process"
        direction TB
        TrainingData["Training Data<br>(Query-API Pairs)"] --> DataLoader["DataLoader"]
        DataLoader --> MultipleNegativesRankingLoss["Multiple Negatives<br>Ranking Loss"]
        PretrainedModel["Pretrained Transformer"] --> SentenceTransformer["SentenceTransformer<br>Model"]
        SentenceTransformer --> Optimizer["Optimizer<br>(with Learning Rate)"]
        MultipleNegativesRankingLoss --> Optimizer
        Optimizer --> TrainedModel["Trained API<br>Retrieval Model"]
    end
```

Sources: [toolbench/retrieval/train.py:94-106]()

### Training Data Preparation

The model requires three main training data components:
1. Corpus of API descriptions (`corpus.tsv`)
2. Training queries (`train.query.txt`)
3. Relevance judgments connecting queries to APIs (`qrels.train.tsv`)

Each training example consists of a query-API pair with a relevance label. The training process optimizes the model to score relevant pairs higher than irrelevant ones.

Sources: [toolbench/retrieval/train.py:71-93]()

### Training Configuration

The training process is configurable with several hyperparameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| model_name | Base transformer model to use | Required |
| num_epochs | Number of training epochs | 5 |
| train_batch_size | Batch size for training | 32 |
| learning_rate | Learning rate for optimizer | 2e-5 |
| warmup_steps | Number of warmup steps | 500 |
| max_seq_length | Maximum sequence length | 256 |

Sources: [toolbench/retrieval/train.py:19-34](), [toolbench/retrieval/train.py:46-52]()

## Evaluation Framework

The API Retrieval System includes a comprehensive evaluation framework implemented in the `APIEvaluator` class. This evaluator assesses the quality of API retrievals using standard Information Retrieval metrics.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        direction TB
        TestQueries["Test Queries"] --> ModelEvaluation["Model Evaluation"]
        APIsCorpus["APIs Corpus"] --> ModelEvaluation
        RelevanceJudgments["Relevance Judgments"] --> ModelEvaluation
        ModelEvaluation --> NDCGMetrics["NDCG Metrics<br>Computation"]
        NDCGMetrics --> Results["Evaluation Results<br>(NDCG@1, NDCG@3, NDCG@5)"]
    end
```

Sources: [toolbench/retrieval/api_evaluator.py:58-94](), [toolbench/retrieval/api_evaluator.py:141-206]()

### NDCG Metric

The primary evaluation metric is Normalized Discounted Cumulative Gain (NDCG), which measures the ranking quality of retrieved APIs. The system calculates:
- NDCG@1: Quality of the top-ranked result
- NDCG@3: Quality of the top three results
- NDCG@5: Quality of the top five results

Higher NDCG scores (closer to 1.0) indicate better retrieval performance.

Sources: [toolbench/retrieval/api_evaluator.py:207-250](), [toolbench/retrieval/api_evaluator.py:42-55]()

## Inference Process

During inference, the API Retrieval System works as follows:

```mermaid
flowchart LR
    subgraph "API Retrieval Inference"
        UserQuery["User Query"] --> EncodedQuery["Encoded Query"]
        EncodedQuery --> CosineSimilarity["Cosine Similarity<br>Computation"]
        APIsCorpus["APIs Corpus Embeddings"] --> CosineSimilarity
        CosineSimilarity --> TopKResults["Top-K Results<br>Selection"]
        TopKResults --> RankedAPIs["Ranked APIs with<br>Relevance Scores"]
    end
```

Sources: [toolbench/retrieval/inference_example.py:41-55]()

### Key Inference Steps:

1. Load the trained SentenceTransformer model
2. Encode the user query to get its embedding
3. Compute cosine similarity between the query embedding and all API embeddings
4. Return the top-K most similar APIs with their similarity scores

This process enables the QA pipeline to dynamically select the most appropriate tools for solving a user's task without requiring explicit tool specification.

Sources: [toolbench/retrieval/inference_example.py:24-64]()

## Integration with ToolBench

The API Retrieval System is a key component for enabling open-domain capabilities in ToolBench. It connects with the open-domain QA pipeline to allow the system to:

1. Automatically identify relevant tools for user queries
2. Support queries that don't specify which tools to use
3. Handle a much broader range of user questions by dynamically selecting appropriate APIs

```mermaid
flowchart TD
    subgraph "ToolBench Integration"
        UserQuery["User Query"] --> QAPipelineOpenDomain["qa_pipeline_open_domain.py"]
        QAPipelineOpenDomain --> APIRetriever["API Retriever<br>(SentenceTransformer Model)"]
        APIRetriever --> RelevantAPIs["Relevant APIs"]
        RelevantAPIs --> ToolLLM["ToolLLM/ToolLLaMA"]
        ToolLLM --> ToolExecution["Tool Execution"]
        ToolExecution --> Response["Response to User"]
    end
```

Sources: [toolbench/retrieval/inference_example.py:24-64]()

## Technical Requirements

The API Retrieval System has the following dependencies:

- PyTorch
- Sentence Transformers library
- CUDA support (recommended for performance)
- Required Python packages:
  - sentence_transformers
  - torch
  - numpy
  - pandas
  - sklearn

Sources: [requirements.txt:15-30]()

## Conclusion

The API Retrieval System enables ToolBench to operate in an open-domain setting by dynamically identifying and selecting appropriate APIs based on user queries. The system leverages dense retrieval techniques with sentence transformers to match natural language queries with semantically similar API descriptions, providing a flexible and powerful approach to tool selection in natural language processing applications.

---

# Page: Getting Started Guide

# Getting Started Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [requirements.txt](requirements.txt)
- [scripts/inference_chatgpt_pipeline.sh](scripts/inference_chatgpt_pipeline.sh)
- [scripts/inference_davinci_pipeline.sh](scripts/inference_davinci_pipeline.sh)
- [scripts/inference_toolllama_lora_pipeline.sh](scripts/inference_toolllama_lora_pipeline.sh)
- [scripts/inference_toolllama_lora_pipeline_open_domain.sh](scripts/inference_toolllama_lora_pipeline_open_domain.sh)
- [scripts/inference_toolllama_pipeline.sh](scripts/inference_toolllama_pipeline.sh)
- [toolbench/retrieval/inference_example.py](toolbench/retrieval/inference_example.py)
- [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv](toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv)

</details>



This guide provides step-by-step instructions for setting up and using the ToolBench framework. ToolBench is a comprehensive system for developing and evaluating large language models with general tool-use capabilities, including dataset creation, model training, inference, and evaluation. For more specific information about the ToolLLaMA models, see [ToolLLaMA Models](#2), or for details about evaluation, see [Tool Evaluation (ToolEval)](#6).

## Prerequisites

Before getting started with ToolBench, ensure you have:

1. Python 3.9 or higher
2. CUDA-compatible GPU (recommended for training and inference)
3. Git installed

## Installation

### Clone the Repository

```bash
git clone https://github.com/OpenBMB/ToolBench.git
cd ToolBench
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

For ToolEval only:

```bash
pip install -r toolbench/tooleval/requirements.txt
```

Sources: [requirements.txt:1-30]()

### Download and Prepare Data

```bash
wget --no-check-certificate 'https://drive.google.com/uc?export=download&id=1XFjDxVZdUY7TXYF2yvzx3pJlS2fy78jk&confirm=yes' -O data.zip
unzip data.zip
```

## System Architecture Overview

Below is a high-level overview of how the different components in ToolBench interact:

```mermaid
flowchart TB
    subgraph "ToolBench Framework"
        Data["Data Collection"] --> Training["Model Training"]
        Training --> Models["ToolLLaMA Models"]
        Data --> Evaluation["ToolEval"]
        Models --> Pipeline["Inference Pipeline"]
        Pipeline --> Evaluation
    end

    subgraph "Tool Environment"
        RapidAPI["RapidAPI Service"]
        Tools["Tool Definitions"]
        API["API Code & Documentation"]
    end

    Pipeline --> RapidAPI
    Tools --> Pipeline
    API --> Pipeline

    User["User Query"] --> Pipeline
    Pipeline --> Response["Generated Response"]
```

Sources: [README.md:52-62]()

## Configuring API Access

ToolBench can work with either a shared RapidAPI backend or your own RapidAPI key.

### Using ToolBench's RapidAPI Server

1. Fill out the form at https://forms.gle/S4hqVLtnqeXcNTCJA
2. After approval, you'll receive a ToolBench key
3. Set up your environment variable:

```bash
export TOOLBENCH_KEY="your_toolbench_key"
```

### Using Your Own RapidAPI Key

If you prefer to use your own RapidAPI account:

```bash
export RAPIDAPI_KEY="your_rapidapi_key"
```

## Basic Usage

The following sections demonstrate how to use the different components of ToolBench.

### Inference Pipeline Components

```mermaid
flowchart LR
    subgraph "Inference Components"
        direction TB
        QA["qa_pipeline.py"] --> Environment["RapidAPI Wrapper"]
        QA --> Algorithm["Inference Algorithm (DFS/CoT)"]
        OpenDomain["qa_pipeline_open_domain.py"] -.-> Retriever["Tool Retriever"]
        OpenDomain --> QA
    end

    subgraph "Models"
        LLM["ToolLLaMA"] --> QA
        ChatGPT["ChatGPT"] -.-> QA
        TextDavinci["Text-Davinci"] -.-> QA
    end

    subgraph "Input/Output"
        Query["User Query"] --> QA
        QA --> Answer["Generated Answer"]
    end

    Environment --> RapidAPI["RapidAPI Service"]
    Retriever --> Tools["Tool Definitions"]
```

Sources: [README.md:275-368]()

### Running Inference with ToolLLaMA

To run inference with the ToolLLaMA model:

```bash
export PYTHONPATH=./
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model toolllama \
    --model_path ToolBench/ToolLLaMA-2-7b-v2 \
    --max_observation_length 1024 \
    --observ_compress_method truncate \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json \
    --output_answer_file toolllama_dfs_inference_result \
    --toolbench_key $TOOLBENCH_KEY
```

Sources: [scripts/inference_toolllama_pipeline.sh:1-17](), [README.md:284-294]()

### Running Inference with ToolLLaMA-LoRA

For the LoRA version:

```bash
export PYTHONPATH=./
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model toolllama \
    --model_path huggyllama/llama-7b \
    --lora \
    --lora_path ToolBench/ToolLLaMA-7b-LoRA-v1 \
    --max_observation_length 1024 \
    --observ_compress_method truncate \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json \
    --output_answer_file toolllama_lora_dfs_inference_result \
    --toolbench_key $TOOLBENCH_KEY
```

Sources: [scripts/inference_toolllama_lora_pipeline.sh:1-19](), [README.md:299-311]()

### Running Open-Domain Inference

For open-domain inference with API retrieval:

```bash
export PYTHONPATH=./
python toolbench/inference/qa_pipeline_open_domain.py \
    --tool_root_dir data/toolenv/tools/ \
    --corpus_tsv_path data/retrieval/G1/corpus.tsv \
    --retrieval_model_path /path/to/retrieval_model \
    --retrieved_api_nums 5 \
    --backbone_model toolllama \
    --model_path huggyllama/llama-7b \
    --lora \
    --lora_path /path/to/toolllama_lora \
    --max_observation_length 1024 \
    --observ_compress_method truncate \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json \
    --output_answer_file toolllama_lora_dfs_open_domain_inference_result \
    --toolbench_key $TOOLBENCH_KEY
```

Sources: [scripts/inference_toolllama_lora_pipeline_open_domain.sh:1-23](), [README.md:316-331]()

### Running Inference with OpenAI Models

For ChatGPT:

```bash
export OPENAI_KEY="your_openai_key"
export PYTHONPATH=./
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model chatgpt_function \
    --openai_key $OPENAI_KEY \
    --max_observation_length 1024 \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json \
    --output_answer_file chatgpt_dfs_inference_result \
    --toolbench_key $TOOLBENCH_KEY
```

Sources: [scripts/inference_chatgpt_pipeline.sh:1-16](), [README.md:336-348]()

For Text-Davinci-003:

```bash
export OPENAI_KEY="your_openai_key"
export PYTHONPATH=./
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model davinci \
    --openai_key $OPENAI_KEY \
    --max_observation_length 1024 \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json \
    --output_answer_file davinci_dfs_inference_result \
    --toolbench_key $TOOLBENCH_KEY
```

Sources: [scripts/inference_davinci_pipeline.sh:1-16](), [README.md:350-364]()

## API Customization

You can customize APIs to use with ToolBench by following these steps:

### 1. Prepare API Documentation

Create a JSON file describing your API following this format:

```json
{
    "tool_description": "Return hello world.",
    "tool_name": "hello world",
    "title": "hello world",
    "api_list": [
        {
            "name": "get_hello_world",
            "url": "",
            "description": "To get 'hello world'.",
            "method": "GET",
            "required_parameters": [],
            "optional_parameters": []
        }
    ],
    "standardized_name": "hello_world"
}
```

Place this file under `data/toolenv/tools/[Category]/` where `[Category]` can be an existing category or a new one like `Customized`.

### 2. Implement API Code

Create a directory for your API implementation:

```
data/toolenv/tools/Customized/hello_world/
```

Inside this directory, create an `api.py` file with your implementation:

```python
def get_hello_world():
    """
    To get hello world 
    """
    observation = "hello world"
    return observation
```

### 3. Create a Query File

Create a JSON file for your query:

```json
[
    {
        "query": "I want to get a 'hello world' string.",
        "query_id": 200001,
        "api_list": [
            {
                "category_name": "Customized",
                "tool_name": "hello world",
                "api_name": "get_hello_world"
            }
        ]
    }
]
```

### 4. Run Inference with Custom API

```bash
export PYTHONPATH=./
python toolbench/inference/qa_pipeline.py \
    --tool_root_dir data/toolenv/tools/ \
    --backbone_model toolllama \
    --model_path ToolBench/ToolLLaMA-7b \
    --max_observation_length 1024 \
    --observ_compress_method truncate \
    --method DFS_woFilter_w2 \
    --input_query_file /path/to/your/query/file \
    --output_answer_file /path/to/your/output/file \
    --api_customization
```

Sources: [README.md:385-459]()

## Setting Up the Web Interface

ToolBench provides a web UI based on Chatbot UI. The interface consists of two components: a backend server and a web frontend.

### Setting Up the Frontend

```bash
git clone https://github.com/lilbillybiscuit/chatbot-ui-toolllama
cd chatbot-ui-toolllama
npm install
npm run dev
```

This will start the UI at `http://localhost:3000/`.

### Running the Backend Server

```bash
export PYTHONPATH=./
python toolbench/inference/toolbench_server.py \
    --tool_root_dir data/toolenv/tools/ \
    --corpus_tsv_path data/retrieval/G1/corpus.tsv \
    --retrieval_model_path /path/to/retrival_model \
    --retrieved_api_nums 5 \
    --backbone_model toolllama \
    --model_path huggyllama/llama-7b \
    --lora \
    --lora_path /path/to/toolllama_lora \
    --max_observation_length 1024 \
    --method DFS_woFilter_w2 \
    --input_query_file data/test_instruction/G1_instruction.json \
    --output_answer_file toolllama_lora_dfs_open_domain_result \
    --rapidapi_key $RAPIDAPI_KEY
```

The server will be available at `http://localhost:5000/`. To send a request:

```
http://localhost:5000/stream
```

With JSON payload:

```json
{
    "text": "What is the weather in New York today?",
    "top_k": 5,
    "method": "DFS_woFilter_w2"
}
```

Sources: [README.md:467-507]()

## Training Components

If you want to train your own models or retrievers, this section provides the necessary information.

### Data Structure

The ToolBench training data is organized as follows:

```
├── /data/
│  ├── /instruction/        # Instruction data
│  ├── /answer/             # Solution path annotations
│  ├── /toolenv/            # Tool environment data
│  ├── /retrieval/          # Retrieval training data
│  ├── /test_instruction/   # Test queries
│  ├── /test_query_ids/     # Test query IDs
│  ├── toolllama_G123_dfs_train.json  # Preprocessed training data
│  └── toolllama_G123_dfs_eval.json   # Preprocessed evaluation data
```

```mermaid
flowchart TD
    subgraph "Training Data Flow"
        Raw["Raw API Collection"] --> Instruct["Instruction Generation"]
        Instruct --> Training["Training Dataset"]
        Training --> Preprocess["Data Preprocessing"]
        Preprocess --> Final["Final Training Data"]
    end

    subgraph "Training Pipeline"
        Data["toolllama_G123_dfs_train.json"] --> FSDP["FSDP Training (train_mem.py)"]
        Data --> LoRA["LoRA Training (train_lora.py)"]
        FSDP --> FullModel["ToolLLaMA Full Model"]
        LoRA --> LoRAModel["ToolLLaMA-LoRA Model"]
    end

    subgraph "Retriever Pipeline"
        RetrieverData["retrieval/*.tsv"] --> RetrieverTraining["retrieval/train.py"]
        RetrieverTraining --> RetrieverModel["API Retriever Model"]
    end
```

Sources: [README.md:118-146]()

### Training the Retriever

Data preprocessing:

```bash
export PYTHONPATH=./
python preprocess/preprocess_retriever_data.py \
    --query_file data/instruction/G1_query.json \
    --index_file data/test_query_ids/G1_instruction_test_query_ids.json \
    --dataset_name G1 \
    --output_dir data/retrieval/G1
```

Training:

```bash
export PYTHONPATH=./
python toolbench/retrieval/train.py \
    --data_path data/retrieval/G1/ \
    --model_name bert-base-uncased \
    --output_path retrieval_model \
    --num_epochs 5 \
    --train_batch_size 32 \
    --learning_rate 2e-5 \
    --warmup_steps 500 \
    --max_seq_length 256
```

Sources: [README.md:175-196](), [toolbench/retrieval/inference_example.py:1-68]()

### Training ToolLLaMA

Data preprocessing:

```bash
export PYTHONPATH=./
python preprocess/preprocess_toolllama_data.py \
    --tool_data_dir data/answer/G1_answer \
    --method DFS_woFilter_w2 \
    --output_file data/answer/toolllama_G1_dfs.json
```

Full fine-tuning:

```bash
export PYTHONPATH=./
torchrun --nproc_per_node=2 --master_port=20001 toolbench/train/train_mem.py \
    --model_name_or_path huggyllama/llama-7b  \
    --data_path  data/toolllama_G123_dfs_train.json \
    --eval_data_path  data/toolllama_G123_dfs_eval.json \
    --conv_template tool-llama-single-round \
    --bf16 True \
    --output_dir toolllama \
    --num_train_epochs 2 \
    --per_device_train_batch_size 2 \
    --per_device_eval_batch_size 2 \
    --gradient_accumulation_steps 8 \
    --evaluation_strategy "epoch" \
    --prediction_loss_only \
    --save_strategy "epoch" \
    --save_total_limit 8 \
    --learning_rate 5e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.04 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer' \
    --tf32 True \
    --source_model_max_length 2048 \
    --model_max_length 8192 \
    --gradient_checkpointing True \
    --lazy_preprocess True \
    --report_to none
```

LoRA fine-tuning:

```bash
export PYTHONPATH=./
deepspeed --master_port=20001 toolbench/train/train_lora.py \
    --model_name_or_path huggyllama/llama-7b  \
    --data_path  data/toolllama_G123_dfs_train.json \
    --eval_data_path  data/toolllama_G123_dfs_eval.json \
    --conv_template tool-llama-single-round \
    --bf16 True \
    --output_dir toolllama_lora \
    --num_train_epochs 5 \
    --per_device_train_batch_size 4 \
    --per_device_eval_batch_size 2 \
    --gradient_accumulation_steps 2 \
    --evaluation_strategy "epoch" \
    --prediction_loss_only \
    --save_strategy "epoch" \
    --save_total_limit 8 \
    --learning_rate 5e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.04 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --source_model_max_length 2048 \
    --model_max_length 8192 \
    --gradient_checkpointing True \
    --lazy_preprocess True \
    --deepspeed ds_configs/stage2.json \
    --report_to none
```

Sources: [README.md:197-277]()

## Evaluation with ToolEval

ToolEval provides two evaluation metrics:
1. **Pass Rate**: Measures the percentage of tasks successfully completed
2. **Win Rate**: Compares answers from different models to determine preferences

### Evaluation Process

```mermaid
flowchart TB
    subgraph "ToolEval Workflow"
        direction LR
        ModelPreds["Model Predictions"] --> Preprocess["Prediction Preprocessing"]
        Preprocess --> PassRate["Pass Rate Evaluation"]
        Preprocess --> Preference["Preference/Win Rate Evaluation"]
        PassRate --> Results["Evaluation Results"]
        Preference --> Results
    end

    subgraph "Leaderboard"
        PassRateMetric["Pass Rate"] --> Ranking["Model Ranking"]
        WinRateMetric["Win Rate"] --> Ranking
    end

    Results --> Leaderboard["Visualization Dashboard"]
    Leaderboard --> PassRateMetric
    Leaderboard --> WinRateMetric
```

Sources: [README.md:508-522](), [toolbench/tooleval/results/leaderboard###default_evalset###tooleval_gpt-3.5-turbo_normalized###ChatGPT-DFSDT.csv:1-11]()

### Evaluating Pass Rate

```bash
export CONVERTED_ANSWER_PATH=../../data/reproduction_data/model_predictions_converted/
export SAVE_PATH=pass_rate_results
export CANDIDATE_MODEL=chatgpt_cot
export API_POOL_FILE=path/to/your/openai_key_json_file.json

python eval_pass_rate.py \
    --converted_answer_path ${CONVERTED_ANSWER_PATH} \
    --save_path ${SAVE_PATH} \
    --reference_model ${CANDIDATE_MODEL} \
    --test_ids ../../data/test_ids/ \
    --max_eval_threads 20 \
    --evaluate_times 7
```

### Evaluating Win Rate

```bash
export CONVERTED_ANSWER_PATH=../../data/reproduction_data/model_predictions_converted/
export SAVE_PATH=preference_results
export PASS_TARE_PATH=pass_rate_results
export REFERENCE_MODEL=chatgpt_cot
export CANDIDATE_MODEL=gpt-4-0613_cot
export API_POOL_FILE=path/to/your/openai_key_json_file.json

python eval_preference.py \
    --converted_answer_path ${CONVERTED_ANSWER_PATH} \
    --reference_model ${REFERENCE_MODEL} \
    --output_model ${CANDIDATE_MODEL} \
    --test_ids ../../data/test_ids/ \
    --save_path ${SAVE_PATH} \
    --pass_rate_result_path ${PASS_TARE_PATH} \
    --max_eval_threads 20 \
    --use_pass_rate true \
    --evaluate_times 7
```

Sources: [README.md:573-609]()

## Troubleshooting

Here are some common issues and solutions:

### RapidAPI Connection Issues

- Ensure your RapidAPI key or ToolBench key is valid and properly exported
- Check network connectivity to RapidAPI servers
- Verify the API you're trying to use is correctly subscribed

### CUDA Out of Memory

- Reduce batch size with `--per_device_train_batch_size` and `--per_device_eval_batch_size`
- Enable gradient checkpointing with `--gradient_checkpointing True`
- Use LoRA instead of full fine-tuning

### Model Loading Issues

- Check if your model path is correct
- Ensure you have sufficient disk space
- For ToolLLaMA-LoRA, make sure both base model and LoRA weights are specified

## Additional Resources

- **ToolBench Repository**: https://github.com/OpenBMB/ToolBench
- **ToolBench Paper**: https://arxiv.org/abs/2307.16789
- **ToolLLaMA Models**: https://huggingface.co/ToolBench
- **BMTools**: https://github.com/OpenBMB/BMTools
- **Tool Learning Survey**: https://arxiv.org/abs/2304.08354

Sources: [README.md:655-668]()