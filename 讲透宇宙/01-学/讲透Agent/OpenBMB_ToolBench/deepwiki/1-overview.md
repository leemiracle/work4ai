<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ToolBench · page 1 Overview · fetched 2026-11-13 -->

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

