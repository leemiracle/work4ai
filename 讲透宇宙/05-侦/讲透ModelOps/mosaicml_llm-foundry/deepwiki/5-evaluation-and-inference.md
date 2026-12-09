<!-- source: DeepWiki mcp.deepwiki.com · repo mosaicml/llm-foundry · page 5 Evaluation and Inference · fetched 2026-11-28 -->

# Evaluation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/command_utils/eval.py](llmfoundry/command_utils/eval.py)
- [llmfoundry/eval/__init__.py](llmfoundry/eval/__init__.py)
- [llmfoundry/eval/datasets/__init__.py](llmfoundry/eval/datasets/__init__.py)
- [llmfoundry/eval/datasets/in_context_learning_evaluation.py](llmfoundry/eval/datasets/in_context_learning_evaluation.py)
- [llmfoundry/eval/datasets/utils.py](llmfoundry/eval/datasets/utils.py)
- [llmfoundry/eval/metrics/__init__.py](llmfoundry/eval/metrics/__init__.py)
- [llmfoundry/eval/metrics/nlp.py](llmfoundry/eval/metrics/nlp.py)
- [llmfoundry/metrics/__init__.py](llmfoundry/metrics/__init__.py)
- [scripts/eval/README.md](scripts/eval/README.md)
- [scripts/eval/local_data/programming/human_eval.jsonl](scripts/eval/local_data/programming/human_eval.jsonl)
- [scripts/eval/yamls/eval_gauntlet.yaml](scripts/eval/yamls/eval_gauntlet.yaml)
- [scripts/eval/yamls/eval_gauntlet_v0.1.yaml](scripts/eval/yamls/eval_gauntlet_v0.1.yaml)
- [scripts/eval/yamls/tasks.yaml](scripts/eval/yamls/tasks.yaml)
- [scripts/inference/README.md](scripts/inference/README.md)
- [scripts/inference/convert_hf_mpt_to_ft.py](scripts/inference/convert_hf_mpt_to_ft.py)
- [scripts/inference/convert_hf_to_onnx.py](scripts/inference/convert_hf_to_onnx.py)
- [scripts/inference/hf_chat.py](scripts/inference/hf_chat.py)
- [scripts/inference/hf_generate.py](scripts/inference/hf_generate.py)
- [scripts/inference/run_mpt_with_ft.py](scripts/inference/run_mpt_with_ft.py)
- [tests/eval/test_nlp_metrics.py](tests/eval/test_nlp_metrics.py)

</details>



This page documents the evaluation and inference systems in LLM Foundry. The evaluation system is designed for measuring model performance using in-context learning (ICL) tasks, while the inference tools support text generation, chat interfaces, and model conversion utilities for deploying trained models.

## System Overview

LLM Foundry provides comprehensive tools for both evaluation and inference, allowing users to:
- Evaluate models on a diverse set of benchmarks with the Evaluation Gauntlet.
- Generate text with trained models through interactive scripts.
- Create chat interfaces for conversational models.
- Convert models between different formats for deployment.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        EvalScript["eval.py"]
        ICLTasks["ICL Task Datasets"]
        EvalGauntlet["Evaluation Gauntlet"]
        EvalMetrics["Metrics"]
    end
    
    subgraph "Inference Tools"
        HFGenerate["hf_generate.py"]
        HFChat["hf_chat.py"]
        ModelConversion["Conversion Utilities"]
    end
    
    subgraph "Model Formats"
        ComposerCP["Composer Checkpoints"]
        HFModel["HuggingFace Models"]
        ONNXModel["ONNX"]
        FTModel["FasterTransformer"]
    end
    
    EvalScript --> ICLTasks
    EvalScript --> EvalGauntlet
    ICLTasks --> EvalMetrics
    
    ModelConversion -->|"convert_composer_to_hf.py"| HFModel
    ComposerCP --> ModelConversion
    HFModel --> HFGenerate
    HFModel --> HFChat
    HFModel -->|"convert_hf_to_onnx.py"| ONNXModel
    HFModel -->|"convert_hf_mpt_to_ft.py"| FTModel
```

Sources: [scripts/eval/README.md:1-154](), [scripts/inference/README.md:1-238]()

## Evaluation System

The evaluation system centers around In-Context Learning (ICL) evaluation, which measures a model's ability to solve problems without specific fine-tuning by using few-shot examples provided in the prompt context [scripts/eval/README.md:1-3](). For details, see [Evaluation System](#5.1).

### In-Context Learning (ICL) Evaluation

ICL evaluation assesses a language model's ability to perform tasks by providing examples in context, testing its capacity to learn from examples and generalize to new instances [llmfoundry/eval/datasets/in_context_learning_evaluation.py:51-68]().

```mermaid
flowchart TD
    subgraph "ICL Evaluation Flow"
        Config["Evaluation Config<br>(YAML)"]
        Tasks["ICL Tasks<br>(tasks.yaml)"]
        EvalGauntlet["Eval Gauntlet<br>(eval_gauntlet.yaml)"]
        
        Model["Model"]
        Tokenizer["Tokenizer"]
        
        TaskEvaluator["Task Evaluator"]
        Results["Evaluation Results<br>(Accuracies & Scores)"]
    end
    
    Config --> Tasks
    Config --> EvalGauntlet
    Tasks --> TaskEvaluator
    Model --> TaskEvaluator
    Tokenizer --> TaskEvaluator
    
    TaskEvaluator --> Results
    EvalGauntlet --> Results
```

Sources: [scripts/eval/README.md:1-45](), [llmfoundry/command_utils/eval.py:43-129]()

### Evaluation Gauntlet

The Evaluation Gauntlet is a collection of ICL benchmarks organized into broad categories of competency, such as world knowledge, commonsense reasoning, and language understanding [scripts/eval/README.md:3-3](). For details, see [In-Context Learning Evaluation](#5.2).

| Category | Description | Example Benchmarks |
|----------|-------------|-------------------|
| World Knowledge | Facts about the world | Jeopardy, MMLU, ARC [scripts/eval/yamls/tasks.yaml:3-32]() |
| Commonsense Reasoning | Common sense understanding | COPA, PIQA, OpenBookQA [scripts/eval/yamls/tasks.yaml:39-68]() |
| Language Understanding | Understanding language | LAMBADA, HellaSwag, Winograd [scripts/eval/yamls/tasks.yaml:70-103]() |
| Symbolic Problem Solving | Math and logic tasks | Elementary Math QA, Simple Arithmetic [scripts/eval/yamls/tasks.yaml:105-153]() |
| Reading Comprehension | Understanding text | SQuAD, PubMedQA, BoolQ [scripts/eval/yamls/tasks.yaml:156-175]() |

Sources: [scripts/eval/README.md:3-3](), [scripts/eval/yamls/tasks.yaml:1-240](), [scripts/eval/yamls/eval_gauntlet.yaml:1-261]()

### ICL Task Types

The evaluation system supports several specialized dataset classes defined in `llmfoundry/eval/datasets/in_context_learning_evaluation.py`:

- `InContextLearningLMTaskDataset`: For predicting continuations [llmfoundry/eval/datasets/in_context_learning_evaluation.py:43-43]().
- `InContextLearningMultipleChoiceTaskDataset`: For selecting from choices via perplexity [llmfoundry/eval/datasets/in_context_learning_evaluation.py:44-44]().
- `InContextLearningSchemaTaskDataset`: For schema-based evaluation [llmfoundry/eval/datasets/in_context_learning_evaluation.py:45-45]().
- `InContextLearningGenerationTaskWithAnswersDataset`: For free-form generation tasks [llmfoundry/eval/datasets/in_context_learning_evaluation.py:46-46]().

Sources: [llmfoundry/eval/datasets/in_context_learning_evaluation.py:41-48]()

## Inference Tools

LLM Foundry provides several tools for interacting with and deploying trained models. For details, see [Text Generation and Chat](#5.3).

### Text Generation and Chat

The `hf_generate.py` script enables text completions using standard HuggingFace parameters like `temperature`, `top_k`, and `top_p` [scripts/inference/hf_generate.py:81-83](). For conversational models, `hf_chat.py` manages `Conversation` history and applies chat templates via the tokenizer [scripts/inference/hf_chat.py:48-182]().

```mermaid
flowchart TD
    subgraph "Chat Logic: scripts/inference/hf_chat.py"
        User["User Input"]
        Conv["Conversation Class"]
        History["history: List[ChatMessage]"]
        Template["tokenizer.apply_chat_template"]
        Gen["model.generate"]
    end
    
    User --> Conv
    Conv --> History
    History --> Template
    Template --> Gen
    Gen --> Conv
```

Sources: [scripts/inference/hf_generate.py:1-151](), [scripts/inference/hf_chat.py:48-182]()

## Model Conversion and Export

LLM Foundry includes utilities for converting models between formats to facilitate deployment. For details, see [Model Conversion and Export](#5.4).

1. **Composer to HuggingFace**: `convert_composer_to_hf.py` extracts the model and tokenizer into a standard HF checkpoint folder [scripts/inference/README.md:19-40]().
2. **HuggingFace to ONNX**: `convert_hf_to_onnx.py` exports models for optimized inference runtimes [scripts/inference/convert_hf_to_onnx.py:81-143]().
3. **MPT to FasterTransformer**: `convert_hf_mpt_to_ft.py` converts MPT models for use with NVIDIA's FasterTransformer [scripts/inference/convert_hf_mpt_to_ft.py:32-117]().

```mermaid
flowchart TD
    subgraph "Conversion Code Entities"
        C2HF["convert_composer_to_hf.py"]
        HF2ONNX["convert_hf_to_onnx.py"]
        MPT2FT["convert_hf_mpt_to_ft.py"]
    end
    
    subgraph "Output Formats"
        HFDir["HuggingFace Folder"]
        ONNX["model.onnx"]
        FT["FasterTransformer Binary"]
    end
    
    C2HF --> HFDir
    HFDir --> HF2ONNX
    HFDir --> MPT2FT
    HF2ONNX --> ONNX
    MPT2FT --> FT
```

Sources: [scripts/inference/README.md:13-238](), [scripts/inference/convert_hf_mpt_to_ft.py:1-174](), [scripts/inference/convert_hf_to_onnx.py:1-244]()

---

