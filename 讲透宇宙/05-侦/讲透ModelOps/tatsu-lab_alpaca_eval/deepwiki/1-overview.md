<!-- source: DeepWiki mcp.deepwiki.com · repo tatsu-lab/alpaca_eval · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update_leaderboard.yml](.github/workflows/update_leaderboard.yml)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/format_export_leaderboards.py](docs/format_export_leaderboards.py)
- [docs/format_sample_sheets.py](docs/format_sample_sheets.py)
- [pytest.ini](pytest.ini)
- [results/airoboros-33b/model_outputs.json](results/airoboros-33b/model_outputs.json)
- [results/airoboros-65b/model_outputs.json](results/airoboros-65b/model_outputs.json)
- [results/phi-2-sft/model_outputs.json](results/phi-2-sft/model_outputs.json)
- [src/alpaca_eval/__init__.py](src/alpaca_eval/__init__.py)
- [src/alpaca_eval/annotators/__init__.py](src/alpaca_eval/annotators/__init__.py)
- [src/alpaca_eval/annotators/base.py](src/alpaca_eval/annotators/base.py)
- [src/alpaca_eval/annotators/pairwise_evaluator.py](src/alpaca_eval/annotators/pairwise_evaluator.py)
- [src/alpaca_eval/completion_parsers.py](src/alpaca_eval/completion_parsers.py)
- [src/alpaca_eval/constants.py](src/alpaca_eval/constants.py)
- [src/alpaca_eval/decoders/cache.py](src/alpaca_eval/decoders/cache.py)
- [src/alpaca_eval/decoders/test.py](src/alpaca_eval/decoders/test.py)
- [src/alpaca_eval/main.py](src/alpaca_eval/main.py)
- [src/alpaca_eval/models_configs/causallm-14b/configs.yaml](src/alpaca_eval/models_configs/causallm-14b/configs.yaml)
- [src/alpaca_eval/models_configs/causallm-14b/prompt.txt](src/alpaca_eval/models_configs/causallm-14b/prompt.txt)
- [src/alpaca_eval/processors.py](src/alpaca_eval/processors.py)
- [src/alpaca_eval/utils.py](src/alpaca_eval/utils.py)
- [tests/integration_tests/test_example_integration.py](tests/integration_tests/test_example_integration.py)
- [tests/test_pairwise_evaluator.py](tests/test_pairwise_evaluator.py)

</details>



AlpacaEval is a framework for automatically evaluating instruction-following language models (LLMs). It provides a standardized methodology for ranking models based on their ability to follow instructions, with a particular focus on controlling for output length bias - a common confounding factor in LLM evaluation. The system employs other LLMs like GPT-4 as automatic annotators to perform pairwise comparisons of model outputs, offering a more scalable and cost-effective alternative to human evaluation while maintaining high correlation with human judgments.

For information about using specific model interfaces, see [Model Interfaces](#4), and for detailed configuration options, see [Configuration System](#5).

## System Purpose and Design Goals

AlpacaEval is designed to address several key challenges in LLM evaluation:

1. **Automation**: Replace expensive, time-consuming human evaluations with automatic evaluators that have high agreement with human judgments
2. **Length Bias Control**: Mitigate the tendency of evaluators to prefer longer outputs regardless of quality
3. **Reproducibility**: Provide consistent, reproducible evaluation results
4. **Efficiency**: Complete evaluations quickly (< 5 minutes) and cheaply (< $10)
5. **Flexibility**: Support various model types and evaluation methodologies

Sources:
- [README.md:59-84]()
- [src/alpaca_eval/__init__.py:1-8]()
- [src/alpaca_eval/constants.py:38-46]()

## System Architecture

```mermaid
flowchart TB
    subgraph "AlpacaEval System"
        CLI["CLI Interface"]
        Annotator["Annotator System"]
        Metrics["Metrics & Leaderboard"]
        GLM["Length-Controlled Win Rate (GLM)"]
        
        subgraph "Model Integration"
            Decoders["Decoder Registry"]
            ModelConfigs["Model Configurations"]
        end
        
        CLI --> Annotator
        CLI --> Metrics
        Annotator --> Metrics
        ModelConfigs --> Decoders
        Decoders --> Annotator
        GLM --> Metrics
    end

    subgraph "External Systems"
        LLMProviders["LLM Providers\n(OpenAI, Anthropic, HuggingFace, etc.)"]
        UserModels["User's Models"]
    end
    
    LLMProviders <--> Decoders
    UserModels <--> Decoders
```

AlpacaEval's architecture is organized around several key components that work together to provide a complete evaluation pipeline. The CLI interface provides the main entry points, the Annotator System handles model output comparison, the Metrics system calculates performance statistics, and the Decoder Registry manages interactions with various model providers.

Sources:
- [src/alpaca_eval/main.py:1-15]()
- [src/alpaca_eval/annotators/base.py:21-22]()
- [src/alpaca_eval/constants.py:9-46]()

## Core Components

### Annotator System

```mermaid
classDiagram
    class BaseAnnotator {
        +annotators_config: AnyPath
        +seed: int
        +primary_keys: list
        +df_annotations
        +__call__(to_annotate, chunksize)
        +annotate_pairs()
        +annotate_head2head()
        +annotate_samples()
    }
    
    class PairwiseAnnotator {
        +input_keys: list
        +output_keys: list 
        +p_label_flip: float
        +annotation_key: str="preference"
        +annotate_pairs()
        +annotate_head2head()
        +annotate_samples()
    }
    
    class SinglePairwiseAnnotator {
        +prompt_template: AnyPath
        +fn_completion_parser: Callable
        +fn_completions: Callable
        +is_shuffle: bool
        +batch_size: int
        +__call__(df_to_annotate)
    }
    
    BaseAnnotator <|-- PairwiseAnnotator
    PairwiseAnnotator ..> SinglePairwiseAnnotator: uses
```

The Annotator System is responsible for comparing outputs from different models on the same instruction. The `PairwiseAnnotator` class is the primary interface for this system. It handles three main workflows:

1. **`annotate_pairs()`**: Evaluates provided pairs of outputs for the same instruction
2. **`annotate_head2head()`**: Compares outputs from two different models on the same set of instructions
3. **`annotate_samples()`**: Samples pairs of outputs from a collection and annotates them

The system uses prompt templates to instruct evaluator LLMs (like GPT-4) to compare outputs, and includes features like output randomization, caching, and structured parsing of responses.

Sources:
- [src/alpaca_eval/annotators/base.py:24-165]()
- [src/alpaca_eval/annotators/pairwise_evaluator.py:1-13]()
- [src/alpaca_eval/annotators/pairwise_evaluator.py:35-72]()

### Evaluation System

```mermaid
flowchart LR
    Input["Input:\n- Model outputs\n- Reference outputs\n- Annotator config"]
    
    subgraph "evaluate() Function"
        Preprocessing["Preprocessing:\n- Load data\n- Get model name\n- Set up parameters"]
        Annotation["Annotation:\n- Use PairwiseAnnotator\n- Compare outputs"]
        MetricsCalculation["Metrics Calculation:\n- Calculate win rate\n- Calculate standard error\n- Length-controlled metrics"]
        OutputGeneration["Output Generation:\n- Generate leaderboard\n- Save annotations"]
    end
    
    Input --> Preprocessing
    Preprocessing --> Annotation
    Annotation --> MetricsCalculation
    MetricsCalculation --> OutputGeneration
    
    Output["Output:\n- Leaderboard\n- Annotations"]
    
    OutputGeneration --> Output
```

The Evaluation System provides the main entry points for using AlpacaEval, primarily through the `evaluate()` and `evaluate_from_model()` functions. The system:

1. Takes model outputs and reference outputs as input
2. Uses the Annotator System to compare the outputs
3. Calculates metrics including win rate and length-controlled win rate
4. Generates and saves a leaderboard and annotations

The system supports evaluating pre-generated outputs or generating outputs from models directly.

Sources:
- [src/alpaca_eval/main.py:17-192]()
- [src/alpaca_eval/main.py:223-376]()

### Length-Controlled Win Rate System (GLM)

```mermaid
flowchart TB
    Annotations[/"Annotations Dataset"/] --> Featurization["Feature Extraction\n(make_dmatrix_for_model)"]
    Featurization --> LogisticModel["Fit Logistic Regression\n(fit_LogisticRegressionCV)"]
    LogisticModel --> NormalizedWinRate["Create test dataset\nwith std_delta_len=0"]
    NormalizedWinRate --> LCWinRate["Length-Controlled\nWin Rate"]
    
    Annotations --> StandardWinRate["Standard Win Rate\nCalculation"]
    
    LCWinRate --> FinalMetrics["Final Metrics"]
    StandardWinRate --> FinalMetrics
```

The Length-Controlled Win Rate System is a key innovation in AlpacaEval. It uses a Generalized Linear Model (GLM) to address the problem of length bias in LLM evaluation, where evaluators tend to prefer longer responses regardless of quality. The system:

1. Extracts features from annotation data, including output length differences
2. Fits a logistic regression model to predict preferences based on these features
3. Uses the model to estimate what the preference would be if output lengths were equal
4. Reports both standard win rate and length-controlled win rate

This approach has been shown to increase correlation with human judgments from 0.93 to 0.98 compared to standard win rate calculations.

Sources:
- [README.md:18-22]()
- [src/alpaca_eval/main.py:28-31]()

## Evaluation Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI Interface
    participant Annotator as Annotator System
    participant Decoder as Decoder System
    participant Metrics as Metrics System
    
    User->>CLI: Call evaluate() or<br>evaluate_from_model()
    
    alt evaluate_from_model()
        CLI->>Decoder: Generate outputs from model
        Decoder-->>CLI: Return model outputs
    end
    
    CLI->>Annotator: Create PairwiseAnnotator
    CLI->>Annotator: Call annotate_head2head()
    
    loop For each instruction
        Annotator->>Decoder: Generate prompt for evaluator
        Decoder-->>Annotator: Return evaluation
        Annotator->>Annotator: Parse preference (1=reference win, 2=model win)
    end
    
    Annotator-->>CLI: Return annotations
    CLI->>Metrics: Calculate metrics
    Metrics-->>CLI: Return win rates and statistics
    CLI-->>User: Return/display leaderboard
```

The typical evaluation workflow in AlpacaEval involves:

1. **Input**: The user provides model outputs to evaluate, a reference model for comparison, and an annotator configuration.
2. **Model Output Generation** (optional): If using `evaluate_from_model()`, AlpacaEval generates outputs from the specified model.
3. **Annotation**: The system uses the configured annotator to compare model outputs with reference outputs.
4. **Metric Calculation**: The system calculates win rates and other statistics.
5. **Output**: The system generates a leaderboard and saves annotations.

The workflow is highly configurable, allowing users to specify different evaluator models, sampling parameters, and output formats.

Sources:
- [src/alpaca_eval/main.py:17-221]()
- [src/alpaca_eval/main.py:223-376]()
- [src/alpaca_eval/annotators/pairwise_evaluator.py:155-193]()

## Model Integration

```mermaid
flowchart TD
    subgraph "get_fn_completions() System"
        Selector["get_fn_completions()"]
        
        subgraph "API-Based Decoders"
            OpenAI["openai_completions"]
            Anthropic["anthropic_completions"]
            HFHub["huggingface_api_completions"]
            Cohere["cohere_completions"]
            Replicate["replicate_completions"]
            Bedrock["bedrock_anthropic_completions"]
        end
        
        subgraph "Local Model Decoders"
            HFLocal["huggingface_local_completions"]
            VLLM["vllm_local_completions"]
        end
        
        Selector --> OpenAI
        Selector --> Anthropic
        Selector --> HFHub
        Selector --> Cohere
        Selector --> Replicate
        Selector --> Bedrock
        Selector --> HFLocal
        Selector --> VLLM
    end
    
    ConfigYAML["Model Config YAML"] --> Selector
```

AlpacaEval includes a flexible system for integrating with various LLM providers through a unified interface. The `get_fn_completions` function serves as a registry that maps model provider names to specific completion functions. This design allows AlpacaEval to work with:

1. **API-Based Models**: OpenAI, Anthropic, HuggingFace Hub, Cohere, Replicate, etc.
2. **Local Models**: HuggingFace models, VLLM-accelerated models

Model configurations are managed through YAML files that specify prompt templates, model parameters, and other settings. This approach allows users to easily add new models or modify existing ones.

Sources:
- [src/alpaca_eval/main.py:291-302]()
- [src/alpaca_eval/models_configs/causallm-14b/configs.yaml:1-15]()
- [src/alpaca_eval/models_configs/causallm-14b/prompt.txt:1-8]()

## Conclusion

AlpacaEval provides a comprehensive framework for evaluating instruction-following language models. Its key strengths include:

1. **Automation**: Replacing expensive human evaluations with automatic annotation
2. **Length Bias Control**: Using GLM to control for output length bias
3. **Flexibility**: Supporting a wide range of models and evaluation methodologies
4. **Efficiency**: Providing quick and cost-effective evaluation
5. **Reproducibility**: Ensuring consistent results through caching and seeding

The system is designed to be modular and extensible, allowing users to adapt it to their specific needs while maintaining the core evaluation methodology.

Sources:
- [README.md:9-22]()
- [README.md:59-85]()

---

