# Page: Overview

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

# Page: Core Evaluation System

# Core Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [pytest.ini](pytest.ini)
- [src/alpaca_eval/__init__.py](src/alpaca_eval/__init__.py)
- [src/alpaca_eval/annotators/__init__.py](src/alpaca_eval/annotators/__init__.py)
- [src/alpaca_eval/annotators/base.py](src/alpaca_eval/annotators/base.py)
- [src/alpaca_eval/annotators/pairwise_evaluator.py](src/alpaca_eval/annotators/pairwise_evaluator.py)
- [src/alpaca_eval/completion_parsers.py](src/alpaca_eval/completion_parsers.py)
- [src/alpaca_eval/decoders/cache.py](src/alpaca_eval/decoders/cache.py)
- [src/alpaca_eval/decoders/test.py](src/alpaca_eval/decoders/test.py)
- [src/alpaca_eval/main.py](src/alpaca_eval/main.py)
- [src/alpaca_eval/processors.py](src/alpaca_eval/processors.py)
- [src/alpaca_eval/utils.py](src/alpaca_eval/utils.py)
- [tests/integration_tests/test_example_integration.py](tests/integration_tests/test_example_integration.py)
- [tests/test_pairwise_evaluator.py](tests/test_pairwise_evaluator.py)

</details>



The Core Evaluation System is the heart of AlpacaEval, providing the fundamental components responsible for evaluating language models through automated comparison of their outputs against reference outputs. This system orchestrates the entire evaluation workflow, from processing model outputs to calculating metrics and generating leaderboards.

For details about specific metrics like the Length-Controlled Win Rate, see [Length-Controlled Win Rate System](#2.1). For information on the specific annotator implementations, see [Annotator System](#2.2).

## System Architecture Overview

```mermaid
flowchart TD
    subgraph "CLI Interface"
        evaluate["evaluate()"]
        evaluate_from_model["evaluate_from_model()"]
        make_leaderboard["make_leaderboard()"]
    end

    subgraph "Annotator System"
        BaseAnnotator["BaseAnnotator (abstract)"]
        PairwiseAnnotator["PairwiseAnnotator"]
        SinglePairwiseAnnotator["SinglePairwiseAnnotator"]
    end

    subgraph "Data Processing"
        convert_to_dataframe["convert_to_dataframe()"]
        load_or_convert_to_dataframe["load_or_convert_to_dataframe()"]
        dataframe_chunk_generator["dataframe_chunk_generator()"]
    end

    subgraph "Metrics Calculation"
        get_winrate["get_winrate()"]
        get_length_controlled_winrate["get_length_controlled_winrate()"]
    end

    subgraph "Data Storage"
        save_leaderboard["Save Leaderboard"]
        save_annotations["Save Annotations"]
        caching["Annotation Caching"]
    end

    evaluate --> PairwiseAnnotator
    evaluate_from_model --> evaluate
    make_leaderboard --> evaluate
    
    PairwiseAnnotator --> BaseAnnotator
    PairwiseAnnotator --> SinglePairwiseAnnotator
    
    PairwiseAnnotator --> get_winrate
    PairwiseAnnotator --> get_length_controlled_winrate
    
    PairwiseAnnotator --> caching
    evaluate --> save_leaderboard
    evaluate --> save_annotations
    
    BaseAnnotator --> convert_to_dataframe
    BaseAnnotator --> load_or_convert_to_dataframe
    BaseAnnotator --> dataframe_chunk_generator
```

Sources: [src/alpaca_eval/__init__.py](), [src/alpaca_eval/main.py](), [src/alpaca_eval/annotators/base.py]()

## Core Evaluation Workflow

The evaluation process follows a consistent pattern regardless of whether evaluating pre-generated outputs or generating outputs on the fly.

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI Interface
    participant Annotator as PairwiseAnnotator
    participant LLM as Evaluator LLM
    participant Metrics as Metrics Calculator
    
    User->>CLI: Provide model outputs
    CLI->>CLI: Load model & reference outputs
    CLI->>Annotator: Initialize with annotators_config
    Annotator->>Annotator: Check cache for existing annotations
    
    loop For each input/output pair
        Annotator->>Annotator: Preprocess data
        Annotator->>Annotator: Randomize output order
        Annotator->>LLM: Request evaluation
        LLM->>Annotator: Return preference
        Annotator->>Annotator: Parse preference
        Annotator->>Annotator: Store in cache
    end
    
    Annotator->>CLI: Return annotations
    CLI->>Metrics: Calculate metrics
    Metrics->>CLI: Return win rate & other metrics
    CLI->>User: Display leaderboard
    CLI->>CLI: Save annotations & leaderboard
```

Sources: [src/alpaca_eval/main.py:17-221](), [src/alpaca_eval/annotators/pairwise_evaluator.py:155-193]()

## Key Components

### CLI Commands

The system exposes three main CLI commands that serve as the primary interfaces for users:

1. **evaluate**: Evaluates a model based on pre-generated outputs
2. **evaluate_from_model**: Generates outputs from a model and then evaluates it
3. **make_leaderboard**: Precomputes a leaderboard for a set of models

| Command | Primary Function | Key Parameters |
|---------|-----------------|----------------|
| evaluate | Compare model outputs against reference outputs | model_outputs, reference_outputs, annotators_config |
| evaluate_from_model | Generate outputs from a model and evaluate | model_configs, reference_model_configs, evaluation_dataset |
| make_leaderboard | Create a comprehensive leaderboard | all_model_outputs, reference_outputs, annotators_config |

Sources: [src/alpaca_eval/main.py:17-221](), [src/alpaca_eval/main.py:223-376](), [src/alpaca_eval/main.py:379-466]()

### Annotator System

The Annotator System is responsible for comparing model outputs against reference outputs using LLM-based evaluators. The system follows a class hierarchy:

```mermaid
classDiagram
    class BaseAnnotator {
        <<abstract>>
        +__call__(to_annotate, chunksize)
        +_preprocess(to_annotate)
        +_annotate(df_to_annotate)
        +_postprocess_and_store_(df_annotated, to_annotate)
        +_merge_annotations(df_to_annotate, df_partially_annotated)
    }
    
    class BaseAnnotatorJSON {
        +save(path)
        +load_(path)
        +_initialize_cache(caching_path)
        +_store_annotations_(df_annotated_to_store)
        +_refresh_annotations_()
    }
    
    class PairwiseAnnotatorLocal {
        +annotate_pairs(to_annotate)
        +annotate_samples(all_outputs)
        +annotate_head2head(outputs_1, outputs_2)
        +set_noise(p_label_flip)
    }
    
    class PairwiseAnnotator {
    }
    
    class SingleAnnotator {
        +__call__(df_to_annotate)
        +_get_prompt_template(prompt_template)
        +_search_fn_completion_parser(fn_completion_parser)
        +_search_processor(processor)
    }
    
    class SinglePairwiseAnnotator {
    }
    
    BaseAnnotator <|-- BaseAnnotatorJSON
    BaseAnnotator <|-- PairwiseAnnotatorLocal
    BaseAnnotatorJSON <|-- PairwiseAnnotator
    PairwiseAnnotatorLocal <|-- PairwiseAnnotator
    SingleAnnotator <|-- SinglePairwiseAnnotator
```

Sources: [src/alpaca_eval/annotators/base.py:24-493](), [src/alpaca_eval/annotators/pairwise_evaluator.py:38-374]()

#### Key Annotation Methods

The PairwiseAnnotator provides three main methods for different annotation scenarios:

1. **annotate_pairs**: Annotates examples containing both `output_1` and `output_2`
2. **annotate_samples**: Samples pairs from a set of outputs and annotates them
3. **annotate_head2head**: Compares two sets of outputs against each other

```mermaid
flowchart TD
    subgraph "PairwiseAnnotator Methods"
        annotate_pairs["annotate_pairs()"]
        annotate_samples["annotate_samples()"]
        annotate_head2head["annotate_head2head()"]
    end
    
    subgraph "Core Logic"
        __call["__call__()"]
        _preprocess["_preprocess()"]
        _annotate["_annotate()"]
        _postprocess["_postprocess_and_store_()"]
    end
    
    subgraph "SingleAnnotator"
        single_annotator["SinglePairwiseAnnotator"]
        fn_completion_parser["fn_completion_parser"]
    end
    
    annotate_pairs --> __call
    annotate_samples --> __call
    annotate_head2head --> __call
    
    __call --> _preprocess
    _preprocess --> _annotate
    _annotate --> single_annotator
    _annotate --> _postprocess
    
    single_annotator --> fn_completion_parser
```

Sources: [src/alpaca_eval/annotators/pairwise_evaluator.py:155-193](), [src/alpaca_eval/annotators/pairwise_evaluator.py:241-263](), [src/alpaca_eval/annotators/pairwise_evaluator.py:66-153]()

### Data Processing and Caching

The system implements several optimizations for efficient evaluation:

1. **Caching**: Annotations are cached on disk to avoid redundant evaluations
2. **Output randomization**: Output order is randomized to eliminate position bias
3. **Batching**: Annotations can be batched to improve throughput 
4. **Chunking**: Data is processed in chunks for memory efficiency

```mermaid
flowchart TD
    subgraph "Data Flow"
        input["Input Data"] --> |"convert_to_dataframe()"| df["DataFrame"]
        df --> |"_preprocess()"| preprocessed["Preprocessed Data"]
        preprocessed --> |"Check Cache"| need_annotation{"Need Annotation?"}
        need_annotation -->|"Yes"| annotate["_annotate()"]
        need_annotation -->|"No"| cached["Use Cached Results"]
        annotate --> |"LLM Evaluation"| raw_annotations["Raw Annotations"]
        raw_annotations --> |"Parse"| annotations["Parsed Annotations"]
        cached --> merge["Merge Results"]
        annotations --> merge
        merge --> |"_postprocess_and_store_()"| final["Final Results"]
    end
```

Sources: [src/alpaca_eval/annotators/base.py:176-228](), [src/alpaca_eval/annotators/base.py:305-344](), [src/alpaca_eval/utils.py:488-519]()

### Metrics Calculation

After annotations are collected, the system calculates various metrics:

1. **Standard Win Rate**: Percentage of times the model output is preferred over the reference
2. **Length-Controlled Win Rate**: Win rate that controls for output length bias using a GLM
3. **Standard Error**: Statistical error of the win rate
4. **Number of Examples**: Total number of evaluated examples

The metrics calculation is encapsulated in functions like `get_winrate` and `get_length_controlled_winrate` in the metrics module.

Sources: [src/alpaca_eval/main.py:179](), [README.md:194-204]()

## Usage Flow

The typical evaluation flow involves:

1. **Providing model outputs**: Either pre-generated or generated on-the-fly
2. **Configuring the annotator**: Choosing an LLM-based evaluator
3. **Running the evaluation**: Comparing model outputs against references
4. **Computing metrics**: Calculating win rates and other statistics
5. **Generating a leaderboard**: Ranking the model against others

```mermaid
flowchart TD
    subgraph "User Input"
        model_outputs["Model Outputs JSON"]
        model_configs["Model Configs YAML"]
        annotators_config["Annotator Config"]
    end
    
    subgraph "CLI Commands"
        evaluate["evaluate()"]
        evaluate_from_model["evaluate_from_model()"]
    end
    
    subgraph "Evaluation Process"
        load_data["Load Data"]
        setup_annotator["Setup Annotator"]
        compare_outputs["Compare Outputs"]
        calculate_metrics["Calculate Metrics"]
        generate_leaderboard["Generate Leaderboard"]
    end
    
    subgraph "Outputs"
        annotations_json["annotations.json"]
        leaderboard_csv["leaderboard.csv"]
        console_output["Console Output"]
    end
    
    model_outputs --> evaluate
    model_configs --> evaluate_from_model
    annotators_config --> evaluate
    annotators_config --> evaluate_from_model
    
    evaluate --> load_data
    evaluate_from_model --> load_data
    load_data --> setup_annotator
    setup_annotator --> compare_outputs
    compare_outputs --> calculate_metrics
    calculate_metrics --> generate_leaderboard
    
    generate_leaderboard --> annotations_json
    generate_leaderboard --> leaderboard_csv
    generate_leaderboard --> console_output
```

Sources: [src/alpaca_eval/main.py:17-221](), [README.md:109-141]()

## Key Design Features

The Core Evaluation System implements several important design features:

1. **Modularity**: Clear separation between CLI commands, annotators, and metrics
2. **Extensibility**: New annotators and metrics can be easily added
3. **Efficiency**: Caching, batching, and chunking for optimal performance
4. **Reproducibility**: Seeded randomization ensures consistent results

These features make the system both powerful for research use and accessible for practical model evaluation.

Sources: [src/alpaca_eval/annotators/base.py:91-142](), [src/alpaca_eval/main.py:28-36]()

## Implementation Notes

The Core Evaluation System carefully handles several edge cases and provides useful features:

1. **Deduplication**: Duplicate examples are filtered out before annotation
2. **Error handling**: Missing annotations are properly handled
3. **Progress tracking**: Chunked operations display progress bars
4. **Output customization**: Leaderboards can be filtered and sorted

The system is designed to be both robust in production environments and flexible for research experimentation.

Sources: [src/alpaca_eval/annotators/base.py:288-303](), [src/alpaca_eval/utils.py:435-462]()

---

# Page: Length-Controlled Win Rate System

# Length-Controlled Win Rate System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [results/Qwen1.5-72B-Chat/model_outputs.json](results/Qwen1.5-72B-Chat/model_outputs.json)
- [results/Qwen1.5-72B-Chat/weighted_alpaca_eval_gpt4_turbo/annotations.json](results/Qwen1.5-72B-Chat/weighted_alpaca_eval_gpt4_turbo/annotations.json)
- [results/gpt4_gamed/model_outputs.json](results/gpt4_gamed/model_outputs.json)
- [results/gpt4_gamed/weighted_alpaca_eval_gpt4_turbo/annotations.json](results/gpt4_gamed/weighted_alpaca_eval_gpt4_turbo/annotations.json)
- [src/alpaca_eval/models_configs/Qwen1.5-72B-Chat/configs.yaml](src/alpaca_eval/models_configs/Qwen1.5-72B-Chat/configs.yaml)
- [src/alpaca_eval/models_configs/Qwen1.5-72B-Chat/prompt.txt](src/alpaca_eval/models_configs/Qwen1.5-72B-Chat/prompt.txt)
- [src/alpaca_eval/models_configs/gpt4_gamed/configs.yaml](src/alpaca_eval/models_configs/gpt4_gamed/configs.yaml)

</details>



The Length-Controlled Win Rate System is a core component of AlpacaEval that addresses output length bias in language model evaluation. This system uses a Generalized Linear Model (GLM) approach to provide more accurate comparisons between models by controlling for the tendency of evaluators to prefer longer outputs regardless of content quality.

For information about the general evaluation approach, see [Core Evaluation System](#2), and for details on the annotator system that generates the preference data, see [Annotator System](#2.2).

## Overview

When evaluating language models using automated or human evaluators, longer responses tend to receive higher scores even when they don't contain better information. The Length-Controlled Win Rate System addresses this bias by using a statistical approach to isolate and control for the effect of output length difference on preference judgments.

```mermaid
flowchart TD
    subgraph "Length-Controlled Win Rate System"
        A["Annotations Data"] --> B["get_length_controlled_winrate()"]
        A --> C["get_winrate()"]
        
        B --> D["_get_featurized_data()"]
        D --> E["make_dmatrix_for_model()"]
        D --> F["Calculate Instruction Difficulty"]
        
        E --> G["fit_LogisticRegressionCV()"]
        
        G --> H["Create Test Dataset with std_delta_len=0"]
        H --> I["Predict Length-Normalized Win Rate"]
        
        C --> J["Calculate Raw Win Rate"]
        
        I --> K["Return Metrics"]
        J --> K
    end
    
    K --> L["Leaderboard Generation"]
```

Sources: Diagram from the high-level system overview provided in the context materials

## Length Bias Problem

Length bias occurs when evaluation systems (both human and AI) systematically favor longer responses over shorter ones, even when the additional content doesn't add value. This creates an unfair advantage for models that produce verbose responses and can lead to misleading conclusions about model quality.

The system addresses this issue by:
1. Quantifying the relationship between response length difference and win rate
2. Creating a controlled environment where length differences are neutralized
3. Calculating a "length-controlled" win rate that better reflects content quality

## Methodology

The Length-Controlled Win Rate System employs a Generalized Linear Model (GLM), specifically logistic regression, to model the relationship between output length and evaluator preferences while accounting for other factors.

```mermaid
flowchart LR
    subgraph "Input Features"
        A1["Output Lengths"]
        A2["Delta Length"]
        A3["Standardized Delta Length"]
        A4["Instruction Difficulty"]
    end
    
    subgraph "GLM Model"
        B["LogisticRegressionCV"]
    end
    
    subgraph "Test Prediction"
        C1["Create Test Dataset"]
        C2["Set std_delta_len = 0"]
        C3["Predict Win Rate"]
    end
    
    A1 --> B
    A2 --> B
    A3 --> B
    A4 --> B
    
    B --> C1
    C1 --> C2
    C2 --> C3
```

Sources: System diagrams in the provided context materials

### Feature Engineering

The system extracts several key features from the annotation data:

1. **Output length features**:
   - Length of first output (typically from the reference model)
   - Length of second output (typically from the model being evaluated)
   - Delta length (difference between output lengths)
   - Standardized delta length (normalized difference)

2. **Instruction difficulty**:
   - Measures how difficult each instruction is to respond to
   - Used as a control variable in the model

### Model Fitting

The system uses scikit-learn's LogisticRegressionCV to fit a model that predicts the probability of the second output winning based on the features described above. Cross-validation is used to prevent overfitting.

### Length-Controlled Prediction

To calculate the length-controlled win rate:
1. The system creates a modified test dataset where the standardized delta length is set to 0
2. It uses the fitted model to predict win probabilities on this modified dataset
3. The average of these predictions becomes the length-controlled win rate

## System Architecture and Integration

The Length-Controlled Win Rate System is integrated into the broader AlpacaEval framework, receiving annotations data and outputting metrics used for evaluation and leaderboard generation.

```mermaid
flowchart TD
    subgraph "Annotation System"
        A1["BaseAnnotator"]
        A2["PairwiseAnnotator"] 
        A3["SinglePairwiseAnnotator"]
    end
    
    subgraph "Length-Controlled Win Rate System"
        B1["get_length_controlled_winrate()"]
        B2["get_winrate()"]
        B3["_get_featurized_data()"]
        B4["fit_LogisticRegressionCV()"]
    end
    
    subgraph "Leaderboard System"
        C1["make_leaderboard()"]
        C2["Model Rankings"]
    end
    
    A2 --> |"annotations.json"| B1
    A2 --> |"annotations.json"| B2
    
    B1 --> B3
    B3 --> B4
    B4 --> B1
    
    B1 --> |"length_controlled_win_rate"| C1
    B2 --> |"win_rate"| C1
    C1 --> C2
```

Sources: System integration diagrams from the provided context materials

## Key Functions

The system includes several key functions:

1. **get_length_controlled_winrate**: The main function that orchestrates the process of calculating the length-controlled win rate.

2. **get_winrate**: Calculates the raw win rate without length control, used for comparison.

3. **_get_featurized_data**: Prepares the data for modeling by extracting relevant features from annotations.

4. **make_dmatrix_for_model**: Creates a properly formatted data matrix for the logistic regression model.

5. **fit_LogisticRegressionCV**: Trains the logistic regression model with cross-validation.

## Usage Example

The Length-Controlled Win Rate System is typically used in the evaluation pipeline after annotations have been collected. Annotations from the evaluation of model outputs are processed to calculate both standard and length-controlled win rates, which are then used to rank models on the leaderboard.

The system consumes annotation data in a specific format, as shown in the sample files. Each annotation includes:
- Instruction prompt
- Output from reference model (output_1)
- Output from evaluated model (output_2)
- Annotator preference score
- Length-related metadata

## Advantages and Limitations

### Advantages
- Provides a more fair comparison between models by controlling for length bias
- Uses a statistically sound approach based on GLM
- Integrates seamlessly with the existing evaluation pipeline
- Allows for comparison between both controlled and uncontrolled metrics

### Limitations
- Assumes a linear relationship between standardized length difference and preference
- May not fully capture all sources of bias in model evaluation
- Requires sufficient annotation data to fit a reliable model

## Input and Output Formats

The system works with annotation data in JSON format, as demonstrated in the sample files provided. Here's an example of the structure:

```
{
  "instruction": "What are the names of some famous actors that started their careers on Broadway?",
  "output_1": "Several famous actors started their careers on Broadway...",
  "generator_1": "gpt4_1106_preview",
  "dataset": "helpful_base",
  "output_2": "Many famous actors got their start on Broadway, including...",
  "generator_2": "Qwen1.5-72B-Chat",
  "annotator": "weighted_alpaca_eval_gpt4_turbo",
  "preference": 1.2568319857,
  "price_per_example": 0.01116,
  "time_per_example": 0.1444249675
}
```

The system outputs metrics including:
- Raw win rate
- Length-controlled win rate
- Confidence intervals
- Statistical significance measures

These metrics are then used in leaderboard generation to rank models based on their performance.

Sources: Sample annotation files from `results/Qwen1.5-72B-Chat/weighted_alpaca_eval_gpt4_turbo/annotations.json` and `results/gpt4_gamed/weighted_alpaca_eval_gpt4_turbo/annotations.json`

---

# Page: Annotator System

# Annotator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [pytest.ini](pytest.ini)
- [src/alpaca_eval/__init__.py](src/alpaca_eval/__init__.py)
- [src/alpaca_eval/analyze.py](src/alpaca_eval/analyze.py)
- [src/alpaca_eval/annotators/__init__.py](src/alpaca_eval/annotators/__init__.py)
- [src/alpaca_eval/annotators/base.py](src/alpaca_eval/annotators/base.py)
- [src/alpaca_eval/annotators/pairwise_evaluator.py](src/alpaca_eval/annotators/pairwise_evaluator.py)
- [src/alpaca_eval/completion_parsers.py](src/alpaca_eval/completion_parsers.py)
- [src/alpaca_eval/decoders/anthropic.py](src/alpaca_eval/decoders/anthropic.py)
- [src/alpaca_eval/decoders/cache.py](src/alpaca_eval/decoders/cache.py)
- [src/alpaca_eval/decoders/openai.py](src/alpaca_eval/decoders/openai.py)
- [src/alpaca_eval/decoders/test.py](src/alpaca_eval/decoders/test.py)
- [src/alpaca_eval/main.py](src/alpaca_eval/main.py)
- [src/alpaca_eval/processors.py](src/alpaca_eval/processors.py)
- [src/alpaca_eval/utils.py](src/alpaca_eval/utils.py)
- [tests/integration_tests/test_example_integration.py](tests/integration_tests/test_example_integration.py)
- [tests/test_analyze.py](tests/test_analyze.py)
- [tests/test_decoders_unit.py](tests/test_decoders_unit.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_pairwise_evaluator.py](tests/test_pairwise_evaluator.py)

</details>



The Annotator System is a core component of AlpacaEval that handles the automated comparison of model outputs to determine which is preferred. It serves as a proxy for human evaluation by using large language models (LLMs) like GPT-4 to judge which of two outputs better fulfills a given instruction. This page explains the architecture, components, and workflow of the annotator system.

For information about how these annotated preferences are used to compute metrics like win rates, see [Length-Controlled Win Rate System](#2.1).

## Architecture Overview

The Annotator System is built around a class hierarchy that enables flexible, configurable automatic evaluation.

```mermaid
classDiagram
    direction TB
    class BaseAnnotator {
        <<Abstract>>
        +__call__(to_annotate) list[dict]
        +primary_keys: list
        #_preprocess(df_to_annotate)
        #_annotate(df_to_annotate)
        #_postprocess_and_store_(df)
    }
    class BaseAnnotatorJSON {
        +save(path)
        +load_(path)
        #_initialize_cache(caching_path)
        #_store_annotations_(df)
    }
    class SingleAnnotator {
        +__call__(df_to_annotate) pd.DataFrame
        +prompt_template: str
        +fn_completions: callable
        +fn_completion_parser: callable
        #_format_prompt(example)
        #_get_completions(prompts)
        #_parse_completions(completions)
    }
    class PairwiseAnnotator {
        +annotation_key = "preference"
        +annotate_pairs(to_annotate)
        +annotate_samples(all_outputs)
        +annotate_head2head(outputs_1, outputs_2)
        +set_noise(p_label_flip)
    }
    class SinglePairwiseAnnotator {
        #_format_prompt(example)
        #_parse_completions(completions)
    }
    
    BaseAnnotator <|-- BaseAnnotatorJSON
    BaseAnnotatorJSON <|-- PairwiseAnnotator
    BaseAnnotator o-- "Many" SingleAnnotator
    SingleAnnotator <|-- SinglePairwiseAnnotator
    PairwiseAnnotator *-- "Many" SinglePairwiseAnnotator
```

Sources: [src/alpaca_eval/annotators/base.py:24-492](). [src/alpaca_eval/annotators/pairwise_evaluator.py:38-354]()

## Key Components

### Base Annotator Classes

The foundation of the system consists of abstract base classes that define the interface and common functionality:

1. **BaseAnnotator**: An abstract class that defines the core interface for all annotators:
   - Manages a pool of annotators
   - Handles preprocessing, annotation, and postprocessing
   - Includes caching and deduplication logic

2. **BaseAnnotatorJSON**: Extends BaseAnnotator with JSON-based caching:
   - Enables saving/loading annotations to/from JSON files
   - Provides persistence between runs

3. **SingleAnnotator**: A concrete class for individual annotators:
   - Formats prompts based on templates
   - Gets completions from LLM APIs
   - Parses completions into structured annotations

Sources: [src/alpaca_eval/annotators/base.py:24-563]()

### Pairwise Annotator Classes

The specialized annotator classes for pairwise comparisons:

1. **PairwiseAnnotator**: The main class for pairwise comparison:
   - Provides methods for comparing pairs of outputs
   - Handles head-to-head evaluation between models
   - Manages noise and randomization for robust evaluation

2. **SinglePairwiseAnnotator**: A specialized version of SingleAnnotator:
   - Implements pairwise-specific prompt formatting
   - Parses pairwise comparison results

Sources: [src/alpaca_eval/annotators/pairwise_evaluator.py:38-354]()

## Annotation Workflow

The annotation process flows through several stages from data preparation to result storage:

```mermaid
flowchart TD
    subgraph "1. Preparation"
        F1["Format Data"]
        P1["Preprocess"]
        R1["Randomize Order"]
    end
    
    subgraph "2. Annotation"
        G1["Generate LLM Prompts"] 
        C1["Get Completions from LLM API"]
        PR1["Parse Completions"]
    end
    
    subgraph "3. Post-Processing"
        PO1["Process Results"]
        S1["Store Annotations"]
        CA1["Cache for Reuse"]
    end
    
    InputData["Model Outputs\nReference Outputs"] --> F1
    F1 --> P1
    P1 --> R1
    R1 --> G1
    G1 --> C1
    C1 --> PR1
    PR1 --> PO1
    PO1 --> S1
    S1 --> CA1
    CA1 --> Results["Structured Annotations"]
```

1. **Preparation**:
   - Model and reference outputs are prepared for comparison
   - Examples are deduplicated and preprocessed
   - The order of outputs is randomized to prevent position bias

2. **Annotation**:
   - Prompts are generated using configurable templates
   - Completions are requested from LLM APIs (e.g., OpenAI, Anthropic)
   - Completions are parsed to extract preference judgments

3. **Post-Processing**:
   - Results are processed into structured annotations
   - Annotations are stored and cached for reuse
   - Final results are returned in a standardized format

Sources: [src/alpaca_eval/annotators/base.py:176-394](), [src/alpaca_eval/main.py:17-220]()

## Integration with API Providers

The Annotator System connects with various LLM providers through the decoder system:

```mermaid
flowchart TD
    subgraph "Annotator System"
        SA["SingleAnnotator"]
        SPA["SinglePairwiseAnnotator"]
    end
    
    subgraph "Decoder System"
        GFC["get_fn_completions"]
        
        subgraph "API Decoders"
            OC["openai_completions"]
            AC["anthropic_completions"]
            HC["huggingface_api_completions"]
            CC["cohere_completions"]
        end
    end
    
    subgraph "Parser System"
        CP["Completion Parsers"]
        RP["regex_parser"]
        JP["json_parser"]
        PP["pipeline_meta_parser"]
    end
    
    SPA -- "_get_completions()" --> GFC
    GFC --> OC
    GFC --> AC
    GFC --> HC
    GFC --> CC
    
    SPA -- "_parse_completions()" --> CP
    CP --> RP
    CP --> JP
    CP --> PP
    
    OC --> "OpenAI API"
    AC --> "Anthropic API"
    HC --> "HuggingFace API"
    CC --> "Cohere API"
```

The SingleAnnotator (and its subclass SinglePairwiseAnnotator) use the decoder system to communicate with various LLM providers. This modular approach allows easy integration with different backends.

Sources: [src/alpaca_eval/decoders/openai.py:23-356](), [src/alpaca_eval/decoders/anthropic.py:18-169]()

## Annotator Configurations

Annotators are highly configurable through YAML configuration files. These configs specify:

1. The prompt template to use
2. The completion function to call
3. The parser to extract preferences
4. Various hyperparameters for the evaluation

Each annotator can be customized for different evaluation scenarios, such as:
- Simple pairwise comparisons
- Chain-of-thought reasoning
- Function calling for structured outputs

Example annotator configuration structure:

```
annotator_name:
  prompt_template: path/to/prompt.txt
  fn_completions: openai_completions
  completions_kwargs:
    model_name: gpt-4
    temperature: 0
  fn_completion_parser: regex_parser
  completion_parser_kwargs:
    outputs_to_match:
      1: "regex_for_output_1"
      2: "regex_for_output_2"
```

Sources: [src/alpaca_eval/annotators/base.py:91-142]()

## Completion Parsing System

After getting completions from the LLM, the Annotator System uses specialized parsers to extract structured preference judgments:

```mermaid
flowchart LR
    subgraph "Completion Parsers"
        RP["regex_parser"]
        JP["json_parser"]
        LP["lmsys_parser"]
        RKP["ranking_parser"]
        PP["pipeline_meta_parser"]
    end
    
    Raw["Raw LLM\nCompletion"] --> Parsers
    
    subgraph "Parsers"
        RP
        JP
        LP
        RKP
        PP
    end
    
    Parsers --> Structured["Structured\nPreference\n(1, 2, or value\nbetween 1-2)"]
    
    style Raw fill:none,stroke:black
    style Structured fill:none,stroke:black
```

The parsers convert raw text completions from LLMs into numeric preference values:
- `1`: The first output (reference) is preferred
- `2`: The second output (model being evaluated) is preferred
- Values between 1-2: Degree of preference (used with weighted annotators)

Different parsers handle different formats:
- **regex_parser**: Uses regular expressions to match patterns in text
- **json_parser**: Extracts preferences from JSON-formatted completions
- **lmsys_parser**: Specialized for LMSYS-style scoring
- **ranking_parser**: Extracts rankings from structured outputs
- **logprob_parser**: Uses token probabilities for weighted preferences

Sources: [src/alpaca_eval/completion_parsers.py:39-364]()

## Key Usage Patterns

### 1. Head-to-Head Comparison

The most common usage pattern is head-to-head comparison between a model's outputs and reference outputs:

```python
# Create annotator
annotator = PairwiseAnnotator(annotators_config="weighted_alpaca_eval_gpt4_turbo")

# Annotate head-to-head
annotations = annotator.annotate_head2head(
    outputs_1=reference_outputs,  # Reference model outputs
    outputs_2=model_outputs       # Model being evaluated
)
```

This is what the `evaluate` function uses internally to compare models to a reference.

### 2. Annotation Caching

A key feature of the Annotator System is its robust caching:

```python
# Annotations are cached at initialization
annotator = PairwiseAnnotator(
    annotators_config="weighted_alpaca_eval_gpt4_turbo",
    caching_path="path/to/cache.json"
)

# Annotations are loaded from cache if available
annotations = annotator.annotate_head2head(outputs_1, outputs_2)

# Annotations are saved to cache automatically
```

This makes evaluations faster, cheaper, and reproducible because previously computed annotations are reused.

Sources: [src/alpaca_eval/annotators/base.py:496-561](), [src/alpaca_eval/main.py:135-162]()

## Annotator System in Context

The Annotator System sits at the heart of AlpacaEval's evaluation pipeline, connecting model outputs to metrics calculation:

```mermaid
flowchart TD
    subgraph "AlpacaEval Pipeline"
        direction LR
        EV["evaluate()"] --> AN
        
        subgraph AN["Annotation"]
            PAN["PairwiseAnnotator"]
            HTH["annotate_head2head()"]
        end
        
        AN --> MC["Metrics Calculation"]
        
        subgraph MC
            GWR["get_winrate()"]
            GLCWR["get_length_controlled_winrate()"]
        end
        
        MC --> LB["Leaderboard Generation"]
    end
    
    MO["Model Outputs"] --> EV
    RO["Reference Outputs"] --> EV
    LB --> Results["Evaluation Results"]
    
    style MO fill:none,stroke:black
    style RO fill:none,stroke:black
    style Results fill:none,stroke:black
```

When you call `alpaca_eval evaluate`, it:
1. Creates a PairwiseAnnotator with the specified configuration
2. Uses annotate_head2head to compare model and reference outputs 
3. Passes the annotations to metrics calculation
4. Generates a leaderboard with the results

Sources: [src/alpaca_eval/main.py:17-220]()

## Summary

The Annotator System provides a flexible, extensible framework for automatic evaluation of language models. It enables AlpacaEval to:

1. Compare model outputs efficiently using LLMs as judges
2. Support multiple LLM providers through its decoder system
3. Extract structured preference judgments via specialized parsers
4. Cache annotations for reproducibility and cost savings

This system is what makes AlpacaEval an effective alternative to human evaluation, allowing rapid iteration and comparison of instruction-following models.

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [pytest.ini](pytest.ini)
- [src/alpaca_eval/__init__.py](src/alpaca_eval/__init__.py)
- [src/alpaca_eval/annotators/__init__.py](src/alpaca_eval/annotators/__init__.py)
- [src/alpaca_eval/annotators/base.py](src/alpaca_eval/annotators/base.py)
- [src/alpaca_eval/annotators/pairwise_evaluator.py](src/alpaca_eval/annotators/pairwise_evaluator.py)
- [src/alpaca_eval/completion_parsers.py](src/alpaca_eval/completion_parsers.py)
- [src/alpaca_eval/decoders/cache.py](src/alpaca_eval/decoders/cache.py)
- [src/alpaca_eval/decoders/test.py](src/alpaca_eval/decoders/test.py)
- [src/alpaca_eval/main.py](src/alpaca_eval/main.py)
- [src/alpaca_eval/processors.py](src/alpaca_eval/processors.py)
- [src/alpaca_eval/utils.py](src/alpaca_eval/utils.py)
- [tests/integration_tests/test_example_integration.py](tests/integration_tests/test_example_integration.py)
- [tests/test_pairwise_evaluator.py](tests/test_pairwise_evaluator.py)

</details>



This page documents the command-line interface of AlpacaEval, focusing on the available commands, their parameters, and how to use them effectively. For information about the evaluator system that the CLI interfaces with, see [Annotator System](#2.2). For details on model configuration, see [Model Configurations](#5.1).

## Overview

AlpacaEval provides a command-line interface as the primary way to interact with the evaluation system. The CLI allows users to evaluate language models, generate leaderboards, and analyze evaluator performance.

```mermaid
flowchart TD
    User["User"]
    CLI["CLI Interface"]
    Evaluate["evaluate"]
    EvalFromModel["evaluate_from_model"]
    MakeLeaderboard["make_leaderboard"]
    AnalyzeEvals["analyze_evaluators"]
    ModelOutputs["Model Outputs"]
    RefOutputs["Reference Outputs"]
    Annotator["Annotator System"]
    Metrics["Metrics Calculation"]
    Leaderboard["Leaderboard"]
    
    User --> CLI
    CLI --> Evaluate
    CLI --> EvalFromModel
    CLI --> MakeLeaderboard
    CLI --> AnalyzeEvals
    
    Evaluate --> ModelOutputs
    Evaluate --> RefOutputs
    ModelOutputs --> Annotator
    RefOutputs --> Annotator
    Annotator --> Metrics
    Metrics --> Leaderboard
    
    EvalFromModel --> Evaluate
    MakeLeaderboard --> Evaluate
    AnalyzeEvals --> Annotator
```

Sources: [src/alpaca_eval/main.py:1-613](src/alpaca_eval/main.py:1-613), [README.md:113-169](README.md:113-169)

## Commands

AlpacaEval provides four main commands:

| Command | Description |
|---------|-------------|
| `evaluate` | Evaluate a model based on its outputs (default command) |
| `evaluate_from_model` | Evaluate a model by first generating outputs from it |
| `make_leaderboard` | Create a leaderboard for multiple models |
| `analyze_evaluators` | Analyze the performance of evaluators |

Sources: [src/alpaca_eval/main.py:14-15](src/alpaca_eval/main.py:14-15), [README.md:150-169](README.md:150-169)

### Evaluate Command

The `evaluate` command is the default and most commonly used command. It assesses model performance by comparing model outputs against reference outputs.

```mermaid
flowchart TD
    subgraph evaluate["evaluate command"]
        direction LR
        LoadModel["Load Model Outputs"]
        LoadRef["Load Reference Outputs"]
        ComputePref["Compute Preferences"]
        CalcMetrics["Calculate Metrics"]
        SaveResults["Save Results"]
    end
    
    LoadModel --> ComputePref
    LoadRef --> ComputePref
    ComputePref --> CalcMetrics
    CalcMetrics --> SaveResults
    
    ModelOutputs[/"model_outputs.json"/] --> LoadModel
    RefOutputs[/"reference_outputs.json"/] --> LoadRef
    PairwiseAnnotator["PairwiseAnnotator"] --> ComputePref
    GLMWinrate["Length-Controlled Win Rate"] --> CalcMetrics
    
    SaveResults --> Annotations[/"annotations.json"/]
    SaveResults --> Leaderboard[/"leaderboard.csv"/]
```

#### Key Parameters

- `--model_outputs`: Path to the model outputs JSON file or data
- `--reference_outputs`: Path to reference outputs or default dataset
- `--annotators_config`: The annotator configuration to use
- `--name`: Name of the model for the leaderboard
- `--output_path`: Path to save annotations and leaderboard
- `--max_instances`: Maximum number of instances to evaluate (useful for testing)

#### Example Usage

```bash
alpaca_eval --model_outputs 'example/outputs.json' --annotators_config 'weighted_alpaca_eval_gpt4_turbo'
```

Sources: [src/alpaca_eval/main.py:17-222](src/alpaca_eval/main.py:17-222), [README.md:125-146](README.md:125-146)

### Evaluate From Model Command

The `evaluate_from_model` command extends `evaluate` by first generating outputs from a specified model configuration.

```mermaid
flowchart TD
    subgraph evaluate_from_model["evaluate_from_model command"]
        LoadConfig["Load Model Configs"]
        GenOutputs["Generate Model Outputs"]
        GenRefOutputs["Generate Reference Outputs"]
        CallEvaluate["Call evaluate function"]
    end
    
    LoadConfig --> GenOutputs
    LoadConfig --> GenRefOutputs
    GenOutputs --> CallEvaluate
    GenRefOutputs --> CallEvaluate
    
    ModelConfigs[/"model_configs.yaml"/] --> LoadConfig
    EvalDataset[/"Evaluation Dataset"/] --> GenOutputs
    EvalDataset --> GenRefOutputs
    
    CallEvaluate --> Results
    
    Decoder["get_fn_completions()"] --> GenOutputs
    Decoder --> GenRefOutputs
```

#### Key Parameters

- `MODEL_CONFIGS`: Path to model configuration or config dictionary
- `--reference_model_configs`: Path to reference model configuration
- `--evaluation_dataset`: Dataset to evaluate on
- `--max_instances`: Maximum number of instances to evaluate
- `--is_strip_output`: Whether to strip whitespace from outputs
- `--chunksize`: Number of instances to generate before saving

#### Example Usage

```bash
alpaca_eval evaluate_from_model --model_configs 'oasst_pythia_12b' --annotators_config 'alpaca_eval_gpt4_turbo_fn'
```

Sources: [src/alpaca_eval/main.py:223-376](src/alpaca_eval/main.py:223-376), [README.md:596-602](README.md:596-602)

### Make Leaderboard Command

The `make_leaderboard` command creates a comprehensive leaderboard for multiple models against a reference.

```mermaid
flowchart TD
    subgraph make_leaderboard["make_leaderboard command"]
        LoadAllOutputs["Load All Model Outputs"]
        IterateModels["Iterate Over Models"]
        EvalModel["Evaluate Each Model"]
        CompileLeaderboard["Compile Leaderboard"]
    end
    
    LoadAllOutputs --> IterateModels
    IterateModels --> EvalModel
    EvalModel --> CompileLeaderboard
    
    AllModelOutputs[/"all_model_outputs.json"/] --> LoadAllOutputs
    RefOutputs[/"reference_outputs.json"/] --> EvalModel
    
    CompileLeaderboard --> LeaderboardFile[/"leaderboard.csv"/]
    
    EvaluateFunction["evaluate() function"] --> EvalModel
```

#### Key Parameters

- `--leaderboard_path`: Path to save the leaderboard
- `--annotators_config`: Annotator configuration to use
- `--all_model_outputs`: Outputs from all models to include
- `--reference_outputs`: Reference model outputs
- `--leaderboard_mode`: Mode for new leaderboard entries

#### Example Usage

```bash
alpaca_eval make_leaderboard --leaderboard_path "leaderboards/my_leaderboard.csv" --annotators_config "weighted_alpaca_eval_gpt4_turbo"
```

Sources: [src/alpaca_eval/main.py:379-467](src/alpaca_eval/main.py:379-467)

### Analyze Evaluators Command

The `analyze_evaluators` command assesses evaluator performance by comparing with human preferences.

```mermaid
flowchart TD
    subgraph analyze_evaluators["analyze_evaluators command"]
        InitAnalyzer["Initialize Analyzer"]
        GetCrossAnno["Get Cross-Annotations"]
        CalcMetrics["Calculate Evaluator Metrics"]
        SaveResults["Save Results"]
    end
    
    InitAnalyzer --> GetCrossAnno
    GetCrossAnno --> CalcMetrics
    CalcMetrics --> SaveResults
    
    AnnotatorsConfig[/"annotators_config"/] --> InitAnalyzer
    HumanCrossAnno[/"Human Cross-Annotations"/] --> CalcMetrics
    
    SaveResults --> EvalLeaderboard[/"evaluators_leaderboard.csv"/]
    
    PairwiseAnnotator["PairwiseAnnotator"] --> GetCrossAnno
    Analyzer["analyze.Analyzer"] --> CalcMetrics
```

#### Key Parameters

- `--annotators_config`: Annotator configuration to analyze
- `--precomputed_leaderboard`: Path to existing evaluator leaderboard
- `--is_save_leaderboard`: Whether to save the analysis results
- `--max_instances`: Maximum number of instances to analyze
- `--is_single_annotator`: Whether to analyze a single annotator

#### Example Usage

```bash
alpaca_eval analyze_evaluators --annotators_config "weighted_alpaca_eval_gpt4_turbo" --is_save_leaderboard True
```

Sources: [src/alpaca_eval/main.py:469-613](src/alpaca_eval/main.py:469-613)

## Integration with Other Components

The CLI interface sits on top of AlpacaEval's core components and orchestrates their interaction:

```mermaid
flowchart TD
    CLI["CLI Interface"]
    PairwiseAnn["PairwiseAnnotator"]
    Decoders["Decoder System"]
    Metrics["Metrics System"]
    Utils["Utilities"]
    
    CLI --> PairwiseAnn
    CLI --> Decoders
    CLI --> Metrics
    CLI --> Utils
    
    PairwiseAnn --> BaseAnn["BaseAnnotator"]
    PairwiseAnn --> SingleAnn["SinglePairwiseAnnotator"]
    
    Decoders --> CompFn["get_fn_completions()"]
    
    Metrics --> Winrate["get_winrate()"]
    Metrics --> LCWinrate["get_length_controlled_winrate()"]
    
    subgraph Code["Key Code Entities"]
        direction TB
        main.py["main.py: evaluate(), evaluate_from_model(), etc."]
        annotator["pairwise_evaluator.py: PairwiseAnnotator"]
        metrics_py["metrics.py: Metric functions"]
    end
    
    CLI --> Code
```

Sources: [src/alpaca_eval/main.py:1-15](src/alpaca_eval/main.py:1-15), [src/alpaca_eval/annotators/pairwise_evaluator.py:1-12](src/alpaca_eval/annotators/pairwise_evaluator.py:1-12)

## Data Flow

The CLI interface processes data through several stages:

1. **Input**: Model outputs, reference outputs, or configuration for generating outputs
2. **Processing**: Annotation using PairwiseAnnotator to compare outputs
3. **Metrics**: Calculation of win rates and other metrics
4. **Output**: Leaderboard and annotation results in CSV/JSON format

This flow is orchestrated by the main CLI functions in [src/alpaca_eval/main.py](src/alpaca_eval/main.py).

```mermaid
flowchart LR
    Input["Input (JSON/YAML/CSV)"]
    Process["Processing"]
    Metrics["Metrics Calculation"]
    Output["Output (JSON/CSV)"]
    
    Input --> Process
    Process --> Metrics
    Metrics --> Output
    
    subgraph Files["File Formats"]
        direction TB
        ModelOut["Model Outputs (JSON)"]
        RefOut["Reference Outputs (JSON)"]
        ConfigYAML["Configs (YAML)"]
        LeaderboardCSV["Leaderboard (CSV)"]
        AnnotationsJSON["Annotations (JSON)"]
    end
    
    ModelOut --> Process
    RefOut --> Process
    ConfigYAML --> Process
    Process --> AnnotationsJSON
    Metrics --> LeaderboardCSV
```

Sources: [src/alpaca_eval/main.py:124-196](src/alpaca_eval/main.py:124-196), [src/alpaca_eval/utils.py:247-281](src/alpaca_eval/utils.py:247-281)

## Common Usage Patterns

### Basic Evaluation

To evaluate a model using existing outputs:

```bash
alpaca_eval --model_outputs 'path/to/outputs.json'
```

### Generate and Evaluate

To generate outputs from a model and then evaluate:

```bash
alpaca_eval evaluate_from_model --model_configs 'model_name'
```

### Creating Custom Leaderboards

To create a leaderboard with multiple models:

```bash
alpaca_eval make_leaderboard --all_model_outputs 'path/to/all_outputs.json'
```

### Testing Evaluators

To analyze the performance of an evaluator:

```bash
alpaca_eval analyze_evaluators --annotators_config 'evaluator_name'
```

Sources: [README.md:125-146](README.md:125-146), [README.md:596-602](README.md:596-602)

## Environment Configuration

The CLI respects several environment variables:

- `OPENAI_API_KEY`: For OpenAI-based annotators
- `IS_ALPACA_EVAL_2`: Whether to use AlpacaEval 2.0 (default: True)

Custom client configurations can be specified in the `client_configs` directory.

Sources: [README.md:126](README.md:126), [README.md:21](README.md:21)

## Implementation Details

The CLI is implemented using the [Python Fire](https://github.com/google/python-fire) library, which automatically generates command-line interfaces from Python functions. The main entry point is defined in [src/alpaca_eval/__init__.py](src/alpaca_eval/__init__.py), which imports and exposes the functions from [src/alpaca_eval/main.py](src/alpaca_eval/main.py).

Sources: [src/alpaca_eval/__init__.py:1-8](src/alpaca_eval/__init__.py:1-8)

---

# Page: Leaderboard System

# Leaderboard System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update_leaderboard.yml](.github/workflows/update_leaderboard.yml)
- [docs/format_export_leaderboards.py](docs/format_export_leaderboards.py)
- [docs/format_sample_sheets.py](docs/format_sample_sheets.py)
- [docs/index.html](docs/index.html)
- [results/airoboros-33b/model_outputs.json](results/airoboros-33b/model_outputs.json)
- [results/airoboros-65b/model_outputs.json](results/airoboros-65b/model_outputs.json)
- [results/gemma-2-9b-it-DPO/model_outputs.json](results/gemma-2-9b-it-DPO/model_outputs.json)
- [results/gemma-2-9b-it-DPO/weighted_alpaca_eval_gpt4_turbo/annotations.json](results/gemma-2-9b-it-DPO/weighted_alpaca_eval_gpt4_turbo/annotations.json)
- [results/gemma-2-9b-it-SimPO/model_outputs.json](results/gemma-2-9b-it-SimPO/model_outputs.json)
- [results/gemma-2-9b-it-SimPO/weighted_alpaca_eval_gpt4_turbo/annotations.json](results/gemma-2-9b-it-SimPO/weighted_alpaca_eval_gpt4_turbo/annotations.json)
- [results/phi-2-sft/model_outputs.json](results/phi-2-sft/model_outputs.json)
- [src/alpaca_eval/constants.py](src/alpaca_eval/constants.py)
- [src/alpaca_eval/leaderboards/data_AlpacaEval/alpaca_eval_gpt4_leaderboard.csv](src/alpaca_eval/leaderboards/data_AlpacaEval/alpaca_eval_gpt4_leaderboard.csv)
- [src/alpaca_eval/leaderboards/data_AlpacaEval/claude_leaderboard.csv](src/alpaca_eval/leaderboards/data_AlpacaEval/claude_leaderboard.csv)
- [src/alpaca_eval/models_configs/causallm-14b/configs.yaml](src/alpaca_eval/models_configs/causallm-14b/configs.yaml)
- [src/alpaca_eval/models_configs/causallm-14b/prompt.txt](src/alpaca_eval/models_configs/causallm-14b/prompt.txt)

</details>



The Leaderboard System in AlpacaEval provides a framework for ranking and displaying language model performance based on evaluation results. It processes annotation data, calculates metrics (including standard win rates and length-controlled win rates), and maintains both CSV files and a web interface for exploring comparison results.

For information about how models are evaluated to generate the data that feeds into the leaderboard, see the [Core Evaluation System](#2) and [Length-Controlled Win Rate System](#2.1).

## Leaderboard Data Structure

The leaderboard data is stored in CSV files with a standardized format. Each row represents a model's performance metrics against a baseline model (typically GPT-4 or text_davinci_003 depending on the AlpacaEval version).

### CSV Format

| Column | Description |
|--------|-------------|
| name | Model identifier |
| win_rate | Percentage of wins against baseline |
| standard_error | Statistical error margin for the win rate |
| n_wins | Count of wins over baseline |
| n_wins_base | Count of baseline wins |
| n_draws | Count of ties |
| n_total | Total number of comparisons |
| mode | Model category (minimal, verified, community, dev) |
| avg_length | Average output length in characters |
| length_controlled_winrate | Win rate adjusted for output length bias |

Example entries from the leaderboard data:

```
name,win_rate,standard_error,n_wins,n_wins_base,n_draws,n_total,mode,avg_length,length_controlled_winrate
gpt4_1106_preview,97.69900497512438,0.5104849118311993,783,16,5,804,minimal,2049,89.85849210429464
xwinlm-70b-v0.3,97.636815920398,0.5360407516038015,785,19,0,804,community,2113,94.01522563893708
mistral-medium,96.83229813664596,0.6145319996386234,779,25,1,805,minimal,1500,96.83229813664596,91.54314285144824
```

Sources:
- [src/alpaca_eval/leaderboards/data_AlpacaEval/alpaca_eval_gpt4_leaderboard.csv:1-104]()
- [src/alpaca_eval/constants.py:143-146]()

### Storage Locations

Leaderboard files are maintained in separate directories for different AlpacaEval versions:
- AlpacaEval 1: `src/alpaca_eval/leaderboards/data_AlpacaEval/`
- AlpacaEval 2: `src/alpaca_eval/leaderboards/data_AlpacaEval_2/`

The active version is controlled by the `IS_ALPACA_EVAL_2` constant in the constants file.

Sources:
- [src/alpaca_eval/constants.py:39-42]()
- [src/alpaca_eval/constants.py:143-145]()

## Leaderboard Generation Process

### Leaderboard Data Flow

```mermaid
flowchart TD
    A["Model Outputs (.json)"] --> B["Annotator System"]
    B --> C["Annotations (.json)"]
    C --> D["make_leaderboard CLI Command"]
    D --> E["Standard Win Rate Calculation"]
    D --> F["GLM Length-Controlled Win Rate"]
    E --> G["Leaderboard Generation"]
    F --> G
    G --> H["Leaderboard CSV Files"]
    H --> I["GitHub Action"]
    I --> J["Web Leaderboard UI"]
```

Sources:
- [src/alpaca_eval/constants.py:147-165]()
- [docs/format_export_leaderboards.py:1-70]()

### Metric Calculations

The system calculates two primary metrics:

1. **Standard Win Rate**:
   ```
   win_rate = (n_wins / (n_wins + n_wins_base + n_draws)) * 100
   ```
   This represents the percentage of comparisons where the model output was preferred over the baseline.

2. **Length-Controlled Win Rate**: Uses a Generalized Linear Model (GLM) to control for length bias in evaluation:
   - Extracts features from each comparison (including output length difference)
   - Trains a logistic regression model on these features
   - Predicts what the win rate would be if outputs had equal lengths
   - Provides a fairer comparison not biased toward longer outputs

Sources:
- [docs/format_export_leaderboards.py:49-66]()

## Leaderboard Categories

### Category Hierarchy

```mermaid
flowchart TD
    A["All Models"] --> B["Minimal Models"]
    A --> C["Verified Models"]
    A --> D["Community Models"]
    A --> E["Dev Models"]
    
    B --> C
    C --> D
    
    subgraph "Public Leaderboard"
        B["Minimal Models"]
        C["Verified Models"]
        D["Community Models"]
    end
    
    subgraph "Internal Only"
        E["Dev Models"]
    end
```

The modes hierarchy (from most restrictive to least) is defined in `ORDERED_LEADERBOARD_MODES`:

- **minimal**: Core baseline models (e.g., GPT-4, Claude-2) defined in `MINIMAL_MODELS_FOR_NEW_LEADERBOARD`
- **verified**: Models verified by the AlpacaEval team (includes minimal models)
- **community**: Models contributed by the broader research community (includes verified models)
- **dev**: Experimental models not included in public leaderboards

Sources:
- [src/alpaca_eval/constants.py:77]()
- [src/alpaca_eval/constants.py:48-59]()
- [src/alpaca_eval/constants.py:61-74]()
- [src/alpaca_eval/constants.py:198-212]()

## Web Interface

### Interface Components and Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface (index.html)"
    participant CSVs as "PRECOMPUTED_LEADERBOARDS"
    
    User->>UI: Visit leaderboard page
    UI->>CSVs: Request data (default: AlpacaEval 2)
    CSVs-->>UI: Return model data
    UI->>UI: Render table (default: verified filter)
    
    User->>UI: Toggle version (AE1/AE2)
    UI->>CSVs: Request new version data
    CSVs-->>UI: Return version data
    UI->>UI: Update leaderboard
    
    User->>UI: Change filter (verified/community)
    UI->>UI: Apply filter to visible rows
    
    User->>UI: Click model sample link
    UI->>User: Navigate to model outputs file
```

The web interface is implemented in `index.html` and provides:
- Toggle between AlpacaEval 1.0 and 2.0 versions
- Filtering by model category (community, verified)
- Display of both standard win rates and length-controlled win rates
- Links to model samples and source repositories

Sources:
- [docs/index.html:1-435]()
- [docs/index.html:296-428]()

## Automation Pipeline

### CI/CD Workflow

```mermaid
flowchart TD
    A["New Model Results Push to main"] -->|"Trigger if paths match"| B["update_leaderboard.yml Workflow"]
    B -->|"Run"| C["format_sample_sheets.py"]
    B -->|"Run"| D["format_export_leaderboards.py"]
    C -->|"Validate"| E["Model Outputs (.json)"]
    D -->|"Process"| F["get_is_extreme_changes()"]
    D -->|"Format"| G["Leaderboard CSVs"]
    E --> H["Git Commit Changes"]
    F --> G
    G --> H
    H -->|"Push"| I["Update Repository"]
```

The GitHub Action workflow in `update_leaderboard.yml`:
1. Triggers when changes are pushed to the main branch affecting leaderboard or results files
2. Runs validation scripts to ensure model outputs meet formatting requirements
3. Generates updated leaderboard CSVs with proper metrics
4. Exports formatted leaderboard files for the web interface
5. Commits and pushes these changes back to the repository

Sources:
- [.github/workflows/update_leaderboard.yml:1-46]()
- [docs/format_sample_sheets.py:1-77]()
- [docs/format_export_leaderboards.py:1-70]()

## Model Configuration Integration

### Config to Leaderboard Flow

```mermaid
flowchart LR
    A["Model Directory (e.g., causallm-14b)"] -->|"Contains"| B["configs.yaml"]
    B -->|"Defines"| C["prompt_template"]
    B -->|"Defines"| D["fn_completions"]
    B -->|"Defines"| E["pretty_name"]
    B -->|"Defines"| F["link"]
    
    G["format_export_leaderboards.py"] -->|"Reads"| B
    G -->|"Extracts"| E
    G -->|"Extracts"| F
    G -->|"Adds"| H["results/model_name/model_outputs.json links"]
    G -->|"Generates"| I["Leaderboard CSV with UI Metadata"]
```

Model configurations contain fields relevant to the leaderboard:
- `pretty_name`: Display name shown on the leaderboard
- `link`: URL to the model repository or documentation
- Output samples links are generated automatically from the results directory

Sources:
- [src/alpaca_eval/models_configs/causallm-14b/configs.yaml:1-15]()
- [docs/format_export_leaderboards.py:25-46]()

## Adding New Models

To add a new model to the leaderboard, contributors need to:

1. Create a model configuration in `src/alpaca_eval/models_configs/`
2. Generate model outputs for the evaluation set
3. Run evaluations against the baseline model
4. Submit a PR with the model config, outputs, and annotations

The GitHub Action will automatically update the leaderboard when the PR is merged. The repository maintains a set of `MINIMAL_MODELS_FOR_NEW_LEADERBOARD` as reference points for comparisons.

Sources:
- [src/alpaca_eval/constants.py:198-212]()
- [docs/index.html:254-265]()

## Quality Control Measures

The leaderboard system includes several quality control measures:

1. **Format validation**: The `format_sample_sheets.py` script ensures all model outputs follow the required format
2. **Extreme change detection**: The `get_is_extreme_changes()` function identifies suspicious differences between standard and length-controlled win rates
3. **Mode filtering**: Different visibility tiers (minimal, verified, community) provide graded confidence in model results
4. **Consistent baselines**: Each leaderboard version uses a consistent baseline model for comparisons

Sources:
- [docs/format_sample_sheets.py:30-41]()
- [docs/format_export_leaderboards.py:54-66]()

For more details on the evaluation methodologies behind the metrics, see [Length-Controlled Win Rate System](#2.1) and [Annotator System](#2.2).

---

# Page: Model Interfaces

# Model Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/alpaca_eval/decoders/__init__.py](src/alpaca_eval/decoders/__init__.py)
- [src/alpaca_eval/decoders/bedrock_anthropic.py](src/alpaca_eval/decoders/bedrock_anthropic.py)
- [tests/integration_tests/test_decoders_integration.py](tests/integration_tests/test_decoders_integration.py)

</details>



## Purpose and Scope

This document explains how AlpacaEval interfaces with various language models to obtain completions for evaluation. It covers the decoder system architecture, supported model providers, and common interface patterns used across different model integrations. This page focuses specifically on the technical implementation of model interfaces, not on how to configure models (see [Model Configurations](#5.1)) or how the evaluation system uses these interfaces (see [Core Evaluation System](#2)).

## Decoder System Overview

AlpacaEval's model interfaces are implemented through a flexible "decoder" system that abstracts away the specifics of different model providers. This allows the evaluation system to work with various models regardless of whether they're accessed through APIs or run locally.

```mermaid
flowchart TD
    A["AlpacaEval Evaluation System"] --> B["get_fn_completions()"]
    B --> C{"Model Type?"}
    C -->|"API-based"| D["API Decoders"]
    C -->|"Local"| E["Local Decoders"]
    
    D --> F["openai_completions"]
    D --> G["anthropic_completions"]
    D --> H["cohere_completions"]
    D --> I["huggingface_api_completions"]
    D --> J["replicate_completions"]
    D --> K["bedrock_anthropic_completions"]
    D --> L["google_completions"]
    D --> M["jina_chat_completions"]
    
    E --> N["huggingface_local_completions"]
    E --> O["vllm_local_completions"]
    
    P["Prompt Templates"] --> B
```

Sources: [src/alpaca_eval/decoders/__init__.py:1-117](), [tests/integration_tests/test_decoders_integration.py:1-86]()

## The Decoder Registry Pattern

The core of the model interfaces is the `get_fn_completions` function, which serves as a registry for all decoder implementations. This function takes a model name (as a string) or a callable and returns the appropriate decoder function.

```mermaid
flowchart LR
    A["get_fn_completions()"] --> B{"Is input a\ncallable?"}
    B -->|"Yes"| C["Return callable\ndirectly"]
    B -->|"No"| D{"Lookup decoder by name"}
    D --> E["Import appropriate\ndecoder module"]
    E --> F["Return decoder\nfunction"]
    E --> G["ImportError"]
    G --> H["Log helpful error\nmessage with\nrequired packages"]
```

Sources: [src/alpaca_eval/decoders/__init__.py:5-116]()

### Decoder Function Registration

When `get_fn_completions` is called with a string name, it:

1. Attempts to import the corresponding decoder function
2. Catches ImportError and provides a helpful message about missing dependencies
3. Returns the imported function if successful

For example, when requesting "anthropic_completions":

```python
# From src/alpaca_eval/decoders/__init__.py
if name == "anthropic_completions":
    try:
        from .anthropic import anthropic_completions
    except ImportError as e:
        packages = ["anthropic"]
        logging.exception(f"You need {packages} to use anthropic_completions. Error:")
        raise e
    return anthropic_completions
```

Sources: [src/alpaca_eval/decoders/__init__.py:10-18]()

## Common Decoder Interface

All decoder functions in AlpacaEval follow a common interface pattern, making them interchangeable from the perspective of the evaluation system:

```mermaid
classDiagram
    class "Decoder Function" {
        +call(prompts, model_name, **kwargs)
        +return dict
    }
    
    class "Return Dictionary" {
        +completions: list[str]
        +price_per_example: list[float]
        +time_per_example: list[float]
        +completions_all: list
    }
    
    "Decoder Function" --> "Return Dictionary" : returns
```

Sources: [src/alpaca_eval/decoders/bedrock_anthropic.py:20-85](), [tests/integration_tests/test_decoders_integration.py:13-85]()

### Input Parameters

Standard parameters accepted by most decoder functions:

| Parameter | Type | Description |
|-----------|------|-------------|
| prompts | Sequence[str] | List of text prompts to complete |
| model_name | str | Name of the specific model to use |
| max_tokens/max_new_tokens | int | Maximum number of tokens to generate |
| temperature | float | Controls randomness (higher = more random) |
| num_procs | int | Number of parallel processes for batching |
| **decoding_kwargs | dict | Additional model-specific parameters |

Sources: [src/alpaca_eval/decoders/bedrock_anthropic.py:20-42]()

### Return Format

All decoders return a dictionary with these standard keys:

| Key | Type | Description |
|-----|------|-------------|
| completions | list[str] | Generated text completions |
| price_per_example | list[float] | Cost estimates per prompt |
| time_per_example | list[float] | Time taken per prompt |
| completions_all | list | Raw response objects |

Sources: [src/alpaca_eval/decoders/bedrock_anthropic.py:76-85]()

## Supported Model Providers

AlpacaEval supports two main categories of model providers:

### API-Based Providers

These interfaces call external APIs to generate completions:

1. **OpenAI** (`openai_completions`)
   - Interfaces with OpenAI's ChatGPT and GPT-4 models
   - Requires the `openai` package

2. **Anthropic** (`anthropic_completions`) 
   - Interfaces with Anthropic's Claude models
   - Requires the `anthropic` package

3. **Google** (`google_completions`)
   - Interfaces with Google's generative AI models
   - Requires the `google.generativeai` package

4. **Cohere** (`cohere_completions`)
   - Interfaces with Cohere's language models
   - Requires the `cohere` package

5. **Hugging Face API** (`huggingface_api_completions`)
   - Interfaces with models hosted on Hugging Face Inference API
   - Requires the `huggingface_hub` package

6. **Replicate** (`replicate_completions`)
   - Interfaces with models hosted on Replicate
   - Requires the `replicate` package

7. **AWS Bedrock Anthropic** (`bedrock_anthropic_completions`)
   - Interfaces with Anthropic Claude models through AWS Bedrock
   - Requires the `boto3` package

8. **Jina Chat** (`jina_chat_completions`)
   - Interfaces with Jina AI's chat models

Sources: [src/alpaca_eval/decoders/__init__.py:10-103](), [setup.py:36-42]()

### Local Model Providers

These interfaces run models locally:

1. **Hugging Face Local** (`huggingface_local_completions`)
   - Runs Hugging Face transformer models locally
   - Requires packages like `transformers`, `accelerate`, `bitsandbytes`, etc.

2. **VLLM Local** (`vllm_local_completions`)
   - Uses VLLM for efficient local model inference
   - Requires `vllm`, `ray`, and `transformers` packages

Sources: [src/alpaca_eval/decoders/__init__.py:50-93](), [setup.py:25-35]()

## Example Implementation: Bedrock Anthropic

Here's an example of how a typical decoder implementation works, focusing on the Bedrock Anthropic implementation:

```mermaid
flowchart TD
    A["bedrock_anthropic_completions()"] --> B["Process input parameters"]
    B --> C{"num_procs > 1?"}
    C -->|"Yes"| D["Use multiprocessing Pool"]
    C -->|"No"| E["Process sequentially"]
    D --> F["Call _bedrock_anthropic_completion_helper\nfor each prompt"]
    E --> F
    F --> G["Prepare AWS Bedrock client"]
    G --> H["Build request body"]
    H --> I["Call invoke_model API"]
    I --> J["Handle rate limiting\nand other errors"]
    J --> K["Extract completion\nfrom response"]
    K --> L["Return results dictionary"]
```

Sources: [src/alpaca_eval/decoders/bedrock_anthropic.py:20-122]()

## Dependency Management

AlpacaEval uses a modular dependency system to avoid requiring users to install all dependencies for every model provider. Instead, dependencies are grouped into categories like "local" and "api":

```mermaid
flowchart TD
    A["AlpacaEval Package"] --> B["Core Dependencies"]
    A --> C["Optional Dependencies"]
    
    C --> D["local"]
    C --> E["api"]
    C --> F["dev"]
    C --> G["analysis"]
    
    D --> H["accelerate\ntransformers\nbitsandbytes\ntorch\nxformers\npeft\noptimum\neinops\nvllm"]
    E --> I["anthropic\ncohere\nreplicate\nboto3\ngoogle-generativeai"]
```

Users can install specific dependency groups using pip extras:

- `pip install alpaca_eval[api]` - For API-based models
- `pip install alpaca_eval[local]` - For running models locally
- `pip install alpaca_eval[all]` - For all model interfaces

Sources: [setup.py:14-70](), [requirements.txt:1-9]()

## Adding New Model Providers

To add a new model provider to AlpacaEval:

1. Create a new module in the `alpaca_eval/decoders` directory
2. Implement a function that follows the common decoder interface
3. Register the function in `get_fn_completions`
4. Add necessary dependencies to `setup.py`

The modular design makes it straightforward to extend AlpacaEval with new model providers without modifying the core evaluation system.

---

# Page: Decoder System

# Decoder System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/alpaca_eval/decoders/__init__.py](src/alpaca_eval/decoders/__init__.py)
- [src/alpaca_eval/decoders/bedrock_anthropic.py](src/alpaca_eval/decoders/bedrock_anthropic.py)
- [tests/integration_tests/test_decoders_integration.py](tests/integration_tests/test_decoders_integration.py)

</details>



## Purpose and Scope

The Decoder System is a core component of AlpacaEval that handles the integration with various language model providers. It provides a unified interface for generating text completions from different models, whether they are accessed through APIs (like OpenAI, Anthropic, Cohere) or run locally (using Hugging Face models or VLLM). This document explains how the Decoder System works, the supported model integrations, and how to use them.

For information about specific model integrations like OpenAI and Anthropic, see [OpenAI & Anthropic Integration](#4.2). For Hugging Face integration details, see [Hugging Face Integration](#4.3).

Sources: [src/alpaca_eval/decoders/__init__.py:1-117]()

## Architecture Overview

The Decoder System is designed with a registry pattern, using a central function (`get_fn_completions`) that maps decoder names to their implementations. This allows AlpacaEval to support multiple model providers while keeping the core evaluation logic decoupled from the specifics of each model's API.

### Decoder Registry Architecture

```mermaid
flowchart TD
    subgraph "get_fn_completions Registry"
        get_fn["get_fn_completions()"]
        
        subgraph "API-Based Decoders"
            openai["openai_completions"]
            anthropic["anthropic_completions"]
            google["google_completions"]
            hf_api["huggingface_api_completions"]
            cohere["cohere_completions"]
            replicate["replicate_completions"]
            bedrock["bedrock_anthropic_completions"]
            jina["jina_chat_completions"]
        end
        
        subgraph "Local Model Decoders"
            hf_local["huggingface_local_completions"]
            vllm["vllm_local_completions"]
        end
        
        subgraph "Utility Decoders"
            cache["cache_completions"]
            test["test_completions"]
        end
        
        get_fn --> openai
        get_fn --> anthropic
        get_fn --> google
        get_fn --> hf_api
        get_fn --> hf_local
        get_fn --> cohere
        get_fn --> replicate
        get_fn --> vllm
        get_fn --> bedrock
        get_fn --> jina
        get_fn --> cache
        get_fn --> test
    end
```

Sources: [src/alpaca_eval/decoders/__init__.py:5-116]()

## The `get_fn_completions` Function

The central component of the Decoder System is the `get_fn_completions` function, which serves as a registry for different model integrations. It takes a decoder name (as a string) or a callable function and returns the appropriate completion function.

```mermaid
flowchart LR
    subgraph "Input Types"
        string["String Decoder Name"]
        callable["Callable Function"]
    end
    
    subgraph "get_fn_completions"
        check["Check Input Type"]
        import["Import Required Module"]
        validate["Validate Dependencies"]
        return["Return Completion Function"]
        
        check --> |"is string"| import
        check --> |"is callable"| return
        import --> validate
        validate --> |"success"| return
        validate --> |"missing deps"| error["Raise ImportError"]
    end
    
    subgraph "Output"
        completion_fn["Completion Function"]
    end
    
    string --> check
    callable --> check
    return --> completion_fn
```

Usage example:

```python
from alpaca_eval.decoders import get_fn_completions

# Get the OpenAI completion function
openai_fn = get_fn_completions("openai_completions")

# Use it to generate completions
results = openai_fn(prompts=["Tell me a joke."], model_name="gpt-3.5-turbo")
```

The function handles dependency checking, providing helpful error messages when required packages are missing. For example, if you try to use `anthropic_completions` without having the `anthropic` package installed, it will raise an ImportError with instructions.

Sources: [src/alpaca_eval/decoders/__init__.py:5-116]()

## Supported Decoders

The Decoder System supports multiple types of model integrations, categorized as follows:

### API-Based Decoders

These decoders interface with remote API services:

| Decoder Name | Description | Required Packages |
|--------------|-------------|------------------|
| `openai_completions` | OpenAI models (GPT-3.5, GPT-4, etc.) | openai |
| `anthropic_completions` | Anthropic models (Claude) | anthropic |
| `google_completions` | Google Generative AI models | google.generativeai |
| `cohere_completions` | Cohere models | cohere |
| `replicate_completions` | Models hosted on Replicate | replicate |
| `bedrock_anthropic_completions` | Anthropic models via AWS Bedrock | boto3 |
| `jina_chat_completions` | Jina AI chat models | - |
| `huggingface_api_completions` | Models via Hugging Face Inference API | huggingface_hub |

### Local Model Decoders

These decoders run models locally on your machine:

| Decoder Name | Description | Required Packages |
|--------------|-------------|------------------|
| `huggingface_local_completions` | Run Hugging Face models locally | transformers, accelerate, bitsandbytes, xformers, peft, optimum |
| `vllm_local_completions` | Run models with VLLM for faster inference | vllm, ray, transformers |

### Utility Decoders

| Decoder Name | Description | Required Packages |
|--------------|-------------|------------------|
| `cache_completions` | Caches results for faster repeated evaluations | - |
| `test_completions` | For testing purposes | - |

Sources: [src/alpaca_eval/decoders/__init__.py:10-116](), [setup.py:25-42]()

## Anatomy of a Decoder Function

All decoder functions follow a similar pattern, taking prompts and various configuration parameters as input and returning a standardized dictionary of results.

### Common Function Signature

```python
def decoder_completions(
    prompts: Sequence[str],        # List of prompt strings to generate completions for
    model_name: str = "default",   # Name of the specific model to use
    temperature: float = 0.7,      # Controls randomness (lower = more deterministic)
    max_tokens: int = 2048,        # Maximum new tokens to generate
    num_procs: int = 3,            # Number of parallel processes for batch processing
    **decoding_kwargs               # Additional model-specific parameters
) -> dict[str, list]:              # Returns a dictionary with results
```

### Return Value Structure

The standard return structure is a dictionary with the following keys:

```python
{
    "completions": [str],          # List of completion texts
    "price_per_example": [float],  # Cost per completion (if applicable)
    "time_per_example": [float],   # Time taken per completion
    "completions_all": [any]       # Full response objects (optional)
}
```

Here's an example of the `bedrock_anthropic_completions` function structure:

```mermaid
flowchart TD
    subgraph "bedrock_anthropic_completions"
        input["Input Prompts"]
        parallel["Set Up Parallel Processing"]
        process["Process Each Prompt"]
        collect["Collect Responses"]
        format["Format Return Dictionary"]
        output["Return Results"]
        
        input --> parallel
        parallel --> process
        process --> collect
        collect --> format
        format --> output
    end
    
    subgraph "_bedrock_anthropic_completion_helper"
        api_prep["Prepare API Request"]
        api_call["Call Bedrock API"]
        retry["Handle Throttling/Errors"]
        parse["Parse Response"]
        
        api_prep --> api_call
        api_call --> |"success"| parse
        api_call --> |"error"| retry
        retry --> api_call
    end
    
    process --> _bedrock_anthropic_completion_helper
```

Sources: [src/alpaca_eval/decoders/bedrock_anthropic.py:20-122](), [tests/integration_tests/test_decoders_integration.py:14-84]()

## Dependency Management

The Decoder System is designed to be modular, with different dependencies for different model integrations. This allows users to install only the packages they need for the models they plan to use.

AlpacaEval's setup.py defines several package groups:

```python
# Local model packages
PACKAGES_LOCAL = [
    "accelerate", "transformers", "bitsandbytes", 
    "torch", "xformers", "peft", "optimum", 
    "einops", "vllm"
]

# API-based model packages
PACKAGES_ALL_API = [
    "anthropic>=0.18", "cohere<5.0.0a0", 
    "replicate", "boto3>=1.28.58", 
    "google-generativeai"
]
```

These are available as extra dependencies when installing AlpacaEval:

```bash
# For API-based models only
pip install alpaca_eval[api]

# For local models only
pip install alpaca_eval[local]

# For all models
pip install alpaca_eval[all]
```

Sources: [setup.py:25-70]()

## Error Handling

The Decoder System provides helpful error messages when dependencies are missing:

```mermaid
flowchart TD
    subgraph "get_fn_completions"
        try["Try to import decoder module"]
        catch["Catch ImportError"]
        log["Log missing packages"]
        re_raise["Re-raise with helpful message"]
    end
    
    try --> |"success"| return["Return decoder function"]
    try --> |"failure"| catch
    catch --> log
    log --> re_raise
```

For example, when trying to use `anthropic_completions` without the `anthropic` package:

```
ImportError: You need ['anthropic'] to use anthropic_completions. Error: ...
```

The decoders also handle API-specific errors, such as rate limiting and throttling, with appropriate retry mechanisms.

Sources: [src/alpaca_eval/decoders/__init__.py:10-103](), [src/alpaca_eval/decoders/bedrock_anthropic.py:113-120]()

## Integration with the Evaluation System

The Decoder System integrates with the rest of AlpacaEval through the evaluation commands. When you run an evaluation, the system:

1. Loads model configurations from YAML files
2. Gets the appropriate decoder function through `get_fn_completions`
3. Uses the decoder to generate completions for the evaluation prompts
4. Passes the completions to annotators for evaluation

```mermaid
flowchart LR
    subgraph "Evaluation Flow"
        config["Load Model Configuration"]
        get_decoder["Get Decoder Function via get_fn_completions"]
        generate["Generate Completions"]
        evaluate["Evaluate Completions"]
        metrics["Calculate Metrics"]
        
        config --> get_decoder
        get_decoder --> generate
        generate --> evaluate
        evaluate --> metrics
    end
```

Sources: [tests/integration_tests/test_decoders_integration.py:14-84]()

## Using Custom Decoders

In addition to the built-in decoders, you can pass your own completion function directly to `get_fn_completions`:

```python
def my_custom_completions(prompts, **kwargs):
    # Your custom completion logic here
    return {
        "completions": ["Custom response 1", "Custom response 2"],
        "price_per_example": [0, 0],
        "time_per_example": [0, 0]
    }

# Pass the function directly
completion_fn = get_fn_completions(my_custom_completions)
```

This allows for easy extension of AlpacaEval to support additional model providers or custom inference setups.

Sources: [src/alpaca_eval/decoders/__init__.py:5-8]()

---

# Page: OpenAI & Anthropic Integration

# OpenAI & Anthropic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/alpaca_eval/analyze.py](src/alpaca_eval/analyze.py)
- [src/alpaca_eval/decoders/anthropic.py](src/alpaca_eval/decoders/anthropic.py)
- [src/alpaca_eval/decoders/openai.py](src/alpaca_eval/decoders/openai.py)
- [tests/test_analyze.py](tests/test_analyze.py)
- [tests/test_decoders_unit.py](tests/test_decoders_unit.py)
- [tests/test_main.py](tests/test_main.py)

</details>



This page documents how AlpacaEval integrates with OpenAI's and Anthropic's language models through their respective APIs. This integration enables users to leverage these models for both generating completions to evaluate and as evaluators themselves. For information about other model integrations, see [Hugging Face Integration](#4.3), [VLLM Integration](#4.4), and [Other Model Integrations](#4.5). For details about the decoder system that manages these integrations, see [Decoder System](#4.1).

## Integration Architecture

The OpenAI and Anthropic integrations are part of the decoder system, which provides a unified interface for generating completions from different model providers. These integrations handle API authentication, request formatting, response parsing, error handling, and pricing calculation.

```mermaid
flowchart TD
    subgraph "AlpacaEval Decoder System"
        get_fn_completions["get_fn_completions()"]
        
        subgraph "OpenAI Integration"
            openai_completions["openai_completions()"]
            openai_completion_helper["_openai_completion_helper()"]
            requires_chatml["_requires_chatml()"]
            get_price_per_token_openai["_get_price_per_token()"]
        end
        
        subgraph "Anthropic Integration"
            anthropic_completions["anthropic_completions()"]
            anthropic_completion_helper["_anthropic_completion_helper()"]
            get_price_per_token_anthropic["_get_price_per_token()"]
        end
        
        get_fn_completions --> openai_completions
        get_fn_completions --> anthropic_completions
        
        openai_completions --> openai_completion_helper
        openai_completions --> requires_chatml
        openai_completions --> get_price_per_token_openai
        
        anthropic_completions --> anthropic_completion_helper
        anthropic_completions --> get_price_per_token_anthropic
    end
    
    subgraph "External Services"
        openai_api["OpenAI API"]
        anthropic_api["Anthropic API"]
    end
    
    openai_completion_helper --> openai_api
    anthropic_completion_helper --> anthropic_api
    
    subgraph "AlpacaEval Core"
        annotators["Annotator System"]
        cli["CLI Commands"]
    end
    
    cli --> get_fn_completions
    get_fn_completions --> annotators
```

Sources: [src/alpaca_eval/decoders/openai.py](), [src/alpaca_eval/decoders/anthropic.py]()

## OpenAI Integration

The OpenAI integration is implemented in `openai_completions`, which allows for generating completions from any OpenAI model, including both chat models (like GPT-3.5-Turbo and GPT-4) and completion models (like text-davinci-003).

### API Interface and Parameters

```mermaid
classDiagram
    class openai_completions {
        +prompts: Sequence[str]
        +model_name: str
        +max_tokens: Union[int, Sequence[int]]
        +tokens_to_favor: Optional[Sequence[str]]
        +tokens_to_avoid: Optional[Sequence[str]]
        +is_skip_multi_tokens_to_avoid: bool
        +is_strip: bool
        +num_procs: Optional[int]
        +batch_size: Optional[int]
        +price_per_token: Optional[float]
        +**decoding_kwargs
        +returns: dict[str, list]
    }
```

Sources: [src/alpaca_eval/decoders/openai.py:23-82]()

The `openai_completions` function accepts:
- A list of prompts to get completions for
- The OpenAI model name to use 
- Parameters for controlling generation:
  - `max_tokens`: Maximum tokens to generate
  - `tokens_to_favor`/`tokens_to_avoid`: Control model output by biasing logits
  - `num_procs`: Controls concurrency for API calls
  - `batch_size`: Number of prompts to send in each API call
  - Additional decoding parameters passed to the OpenAI API

The function returns a dictionary containing:
- `completions`: The generated text responses
- `price_per_example`: Estimated cost for each completion
- `time_per_example`: Time taken for each completion
- `completions_all`: Complete API response data

### API Authentication and Configuration

AlpacaEval supports multiple ways to configure API access:

1. Client configuration files (recommended approach)
2. Environment variables for backward compatibility
3. Direct parameter passing

```mermaid
flowchart TD
    subgraph "Authentication Flow"
        config_path["client_config_path"]
        get_clients["utils.get_all_clients()"]
        
        env_vars["Environment Variables
        OPENAI_API_KEY
        OPENAI_ORGANIZATION_ID
        OPENAI_API_BASE"]
        
        backward_compat["Backward Compatibility
        openai_organization_ids
        openai_api_keys
        openai_api_base"]
        
        config_path --> get_clients
        env_vars --> get_clients
        backward_compat --> get_clients
        
        get_clients --> client_selection["Random Client Selection"]
        client_selection --> api_call["API Call"]
    end
```

Sources: [src/alpaca_eval/decoders/openai.py:181-216]()

### Error Handling and Retries

The OpenAI integration includes robust error handling with automatic retries for transient errors like rate limits. When an error occurs, the system can:

1. Reduce token length if context length is exceeded
2. Switch to a different API key if multiple are provided
3. Implement exponential backoff with sleep between retries

Sources: [src/alpaca_eval/decoders/openai.py:227-297]()

### Support for Chat and Completion Models

The integration automatically detects whether a model requires the ChatML format based on the model name:

```python
def _requires_chatml(model: str) -> bool:
    """Whether a model requires the ChatML format."""
    not_chatml = ("instruct" in model) or ("gpt-3" in model and "turbo" not in model) or (model.startswith("text-"))
    return not not_chatml
```

Sources: [src/alpaca_eval/decoders/openai.py:300-304]()

### Pricing Calculation

The integration includes built-in pricing estimates for common OpenAI models:

```python
def _get_price_per_token(model, price_per_token=None):
    """Returns the price per token for a given model"""
    if price_per_token is not None:
        return float(price_per_token)
    if "gpt-4o-mini-2024-07-18" in model:
        return 0.15 / 1_000_000
    elif "gpt-4-turbo" in model:
        return 0.01 / 1000
    # ... other model pricing ...
```

Sources: [src/alpaca_eval/decoders/openai.py:307-331]()

## Anthropic Integration

The Anthropic integration is implemented in `anthropic_completions`, which allows for generating completions from Claude models.

### API Interface and Parameters

```mermaid
classDiagram
    class anthropic_completions {
        +prompts: Sequence[str]
        +max_tokens_to_sample: Union[int, Sequence[int]]
        +model_name: str
        +num_procs: int
        +price_per_token: Optional[float]
        +client_function_name: Optional[str]
        +requires_chatml: bool
        +**decoding_kwargs
        +returns: dict[str, list]
    }
```

Sources: [src/alpaca_eval/decoders/anthropic.py:18-52]()

The `anthropic_completions` function accepts:
- A list of prompts to get completions for
- The Anthropic model name to use (e.g., "claude-v1", "claude-2")
- Parameters for controlling generation:
  - `max_tokens_to_sample`: Maximum tokens to generate
  - `num_procs`: Controls concurrency for API calls
  - `client_function_name`: Support for different Anthropic API versions
  - Additional decoding parameters passed to the Anthropic API

The function returns the same dictionary structure as `openai_completions`.

### API Authentication

Authentication for Anthropic relies on the `ANTHROPIC_API_KEY` environment variable or directly passed keys.

```mermaid
flowchart TD
    subgraph "Anthropic Authentication"
        api_keys["anthropic_api_keys or ANTHROPIC_API_KEY"]
        key_selection["Random Key Selection"]
        client["anthropic.Anthropic(api_key=anthropic_api_key)"]
        api_call["API Call"]
        
        api_keys --> key_selection
        key_selection --> client
        client --> api_call
    end
```

Sources: [src/alpaca_eval/decoders/anthropic.py:103-120]()

### Error Handling and Retries

Similar to the OpenAI integration, the Anthropic integration includes error handling for:
- Rate limit errors
- API timeouts
- General API errors

The system will switch API keys if multiple are provided and retry with exponential backoff.

Sources: [src/alpaca_eval/decoders/anthropic.py:125-154]()

### Pricing Calculation

The integration includes pricing estimates for Anthropic models:

```python
def _get_price_per_token(model, price_per_token=None):
    """Returns the price per token for a given model"""
    if price_per_token is not None:
        return float(price_per_token)
    elif "claude-v1" in model or "claude-2" in model:
        # https://www-files.anthropic.com/production/images/model_pricing_dec2023.pdf
        return 8 / 1e6  # approximation
    else:
        logging.warning(f"Unknown model {model} for computing price per token.")
        return np.nan
```

Sources: [src/alpaca_eval/decoders/anthropic.py:157-169]()

## Common Features and Architecture

Both OpenAI and Anthropic integrations share similar architecture patterns:

### Parallel Processing

Both integrations support parallel API calls using Python's `ThreadPoolExecutor`:

```mermaid
flowchart TD
    subgraph "Parallel Processing Pattern"
        prompt_batch["Divide Prompts into Batches"]
        thread_pool["ThreadPoolExecutor"]
        process["Process Each Batch in Parallel"]
        collect["Collect All Results"]
        
        prompt_batch --> thread_pool
        thread_pool --> process
        process --> collect
    end
```

Sources: [src/alpaca_eval/decoders/openai.py:144-159](), [src/alpaca_eval/decoders/anthropic.py:76-89]()

### Response Format Standardization

Both integrations standardize their responses to the same format, making them interchangeable from the perspective of the rest of the system.

```mermaid
flowchart TD
    subgraph "Response Processing"
        api_response["API Response"]
        extract_text["Extract Text from Response"]
        calculate_price["Calculate Price per Example"]
        calculate_time["Calculate Time per Example"]
        return_dict["Return Standardized Dictionary"]
        
        api_response --> extract_text
        api_response --> calculate_price
        api_response --> calculate_time
        extract_text --> return_dict
        calculate_price --> return_dict
        calculate_time --> return_dict
    end
```

Sources: [src/alpaca_eval/decoders/openai.py:162-178](), [src/alpaca_eval/decoders/anthropic.py:91-100]()

## Usage Examples

### Basic Usage with OpenAI

```python
from alpaca_eval.decoders.openai import openai_completions

prompts = ["Explain quantum computing in simple terms:", "What's the capital of France?"]
results = openai_completions(
    prompts=prompts,
    model_name="gpt-3.5-turbo",
    max_tokens=100,
    temperature=0.7
)

completions = results["completions"]
```

### Basic Usage with Anthropic

```python
from alpaca_eval.decoders.anthropic import anthropic_completions

prompts = ["<|im_start|>user\nExplain quantum computing in simple terms:\n<|im_end|>"]
results = anthropic_completions(
    prompts=prompts,
    model_name="claude-v1",
    max_tokens_to_sample=100,
    temperature=0.7
)

completions = results["completions"]
```

### Advanced Usage with Token Biasing (OpenAI only)

```python
from alpaca_eval.decoders.openai import openai_completions

results = openai_completions(
    prompts=["Write a brief summary about:"],
    model_name="gpt-4",
    tokens_to_favor=["concise", "clear"],
    tokens_to_avoid=["verbose"],
    temperature=0.5
)
```

## Integration with AlpacaEval System

The OpenAI and Anthropic integrations are typically used in two ways in AlpacaEval:

1. For evaluating model outputs by using models like GPT-4 as judges
2. For generating responses from OpenAI/Anthropic models that will be evaluated

```mermaid
flowchart TD
    subgraph "AlpacaEval System"
        direction TB
        
        subgraph "Evaluation Flow"
            direction LR
            eval_cmd["evaluate command"]
            pair_annotator["PairwiseAnnotator"]
            decoder["get_fn_completions"]
            openai_gpt4["openai_completions (GPT-4)"]
            eval_results["Evaluation Results"]
            
            eval_cmd --> pair_annotator
            pair_annotator --> decoder
            decoder --> openai_gpt4
            openai_gpt4 --> eval_results
        end
        
        subgraph "Model Evaluation Flow"
            direction LR
            model_outputs["Model Outputs to Evaluate"]
            reference["Reference Outputs"]
            compare["Compare Outputs"]
            metrics["Calculate Metrics"]
            
            model_outputs --> compare
            reference --> compare
            compare --> metrics
        end
    end
```

Sources: [src/alpaca_eval/analyze.py](), [tests/test_main.py]()

## API Client Configuration

Both integrations support multiple API keys and customization through environment variables or configuration files.

### OpenAI Client Configuration

```python
# Via environment variables
# OPENAI_API_KEY=your_key
# OPENAI_ORGANIZATION_ID=your_org

# Via direct parameters
results = openai_completions(
    prompts=["Your prompt"],
    model_name="gpt-4",
    client_kwargs={
        "api_key": "your_key",
        "organization": "your_org" 
    }
)
```

### Anthropic Client Configuration

```python
# Via environment variable
# ANTHROPIC_API_KEY=your_key

# Via direct parameters
results = anthropic_completions(
    prompts=["Your prompt"],
    model_name="claude-v1",
    anthropic_api_keys=["your_key1", "your_key2"]
)
```

Sources: [src/alpaca_eval/decoders/openai.py:334-356](), [src/alpaca_eval/decoders/anthropic.py:103-120]()

---

# Page: Hugging Face Integration

# Hugging Face Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/alpaca_eval/decoders/huggingface_api.py](src/alpaca_eval/decoders/huggingface_api.py)
- [src/alpaca_eval/decoders/huggingface_local.py](src/alpaca_eval/decoders/huggingface_local.py)
- [src/alpaca_eval/models_configs/falcon-40b-instruct/configs.yaml](src/alpaca_eval/models_configs/falcon-40b-instruct/configs.yaml)
- [src/alpaca_eval/models_configs/falcon-7b-instruct/configs.yaml](src/alpaca_eval/models_configs/falcon-7b-instruct/configs.yaml)
- [src/alpaca_eval/models_configs/guanaco-33b-api/configs.yaml](src/alpaca_eval/models_configs/guanaco-33b-api/configs.yaml)

</details>



This page documents how AlpacaEval integrates with Hugging Face models for evaluation purposes. AlpacaEval supports two methods of using Hugging Face models: running models locally with the transformers library and using the Hugging Face Inference API. These integrations allow researchers to evaluate a wide range of open-source language models alongside commercial offerings.

For information about other model integrations like OpenAI and Anthropic, see [OpenAI & Anthropic Integration](#4.2). For VLLM-specific integration, see [VLLM Integration](#4.4).

## Architecture Overview

AlpacaEval's Hugging Face integration consists of two main components:

```mermaid
flowchart TD
    subgraph "Hugging Face Integration"
        hf_local["huggingface_local_completions()"]
        hf_api["huggingface_api_completions()"]
    end
    
    subgraph "Core System"
        decoder_system["get_fn_completions()" ]
    end
    
    subgraph "Local Models"
        auto_model["AutoModelForCausalLM"]
        tokenizer["AutoTokenizer"]
        peft["PeftModel (optional)"]
        pipeline["transformers.pipeline()"]
    end
    
    subgraph "Remote API"
        inference_client["InferenceClient"]
        hf_hub["Hugging Face Hub"]
    end
    
    decoder_system --> hf_local
    decoder_system --> hf_api
    
    hf_local --> auto_model
    hf_local --> tokenizer
    hf_local --> peft
    auto_model --> pipeline
    tokenizer --> pipeline
    
    hf_api --> inference_client
    inference_client --> hf_hub
```

Sources: [src/alpaca_eval/decoders/huggingface_local.py:1-166](), [src/alpaca_eval/decoders/huggingface_api.py:1-105]()

## Local Model Integration

The local integration allows you to run Hugging Face models directly on your hardware. This approach offers more control over generation parameters and is typically preferred for smaller models or when you have sufficient computational resources.

### How Local Integration Works

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Decoder as "get_fn_completions()"
    participant HFLocal as "huggingface_local_completions()"
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    participant Pipeline as "transformers.pipeline()"
    
    User->>Decoder: evaluate model with prompts
    Decoder->>HFLocal: pass prompts and config
    
    HFLocal->>Tokenizer: from_pretrained(model_name)
    HFLocal->>Model: from_pretrained(model_name)
    
    alt If adapters_name is provided
        HFLocal->>Model: PeftModel.from_pretrained()
        Model->>Model: merge_and_unload()
    end
    
    alt If batch_size == 1
        HFLocal->>Model: to_bettertransformer()
    end
    
    HFLocal->>Pipeline: create text-generation pipeline
    HFLocal->>Pipeline: generate completions
    Pipeline-->>HFLocal: return generated text
    
    HFLocal-->>Decoder: return completions, timing, pricing
    Decoder-->>User: return results
```

Sources: [src/alpaca_eval/decoders/huggingface_local.py:28-165]()

### Key Features of Local Integration

1. **Model Loading Options**:
   - Support for different precision types (e.g., bfloat16, float16)
   - Automatic device mapping to optimize GPU usage
   - Ability to use adapter models via PEFT

2. **Generation Control**:
   - Batching for efficiency
   - Support for sampling vs. greedy decoding
   - Control over temperature, top_p, and other parameters

3. **Performance Optimizations**:
   - BetterTransformer integration when batch size is 1
   - Sorting prompts by length for efficient batching
   - Tensor operation optimizations

Sources: [src/alpaca_eval/decoders/huggingface_local.py:68-107]()

### Configuration Example for Local Models

```yaml
falcon-7b-instruct:
  prompt_template: "alpaca-7b/prompt.txt"
  fn_completions: "huggingface_local_completions"
  completions_kwargs:
    model_name: "tiiuae/falcon-7b-instruct"
    model_kwargs:
      torch_dtype: 'bfloat16'
      trust_remote_code: True
    max_new_tokens: 2048
    temperature: 0.7
    top_p: 1.0
    do_sample: True
  pretty_name: "Falcon 7B Instruct"
  link: "https://huggingface.co/tiiuae/falcon-7b-instruct"
```

Sources: [src/alpaca_eval/models_configs/falcon-7b-instruct/configs.yaml:1-14](), [src/alpaca_eval/models_configs/falcon-40b-instruct/configs.yaml:1-14]()

## API-Based Integration

The Hugging Face API integration allows you to use models hosted on the Hugging Face Hub without downloading them locally. This is useful for evaluating larger models that might not fit on your local hardware.

### How API Integration Works

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Decoder as "get_fn_completions()"
    participant HFAPI as "huggingface_api_completions()"
    participant Client as "InferenceClient"
    participant Hub as "Hugging Face Hub"
    
    User->>Decoder: evaluate model with prompts
    Decoder->>HFAPI: pass prompts and config
    
    HFAPI->>Client: create InferenceClient(model_name)
    
    alt if num_procs > 1
        HFAPI->>HFAPI: create multiprocessing pool
    end
    
    loop For each prompt
        HFAPI->>Client: text_generation(prompt)
        Client->>Hub: API request
        Hub-->>Client: generated text
        Client-->>HFAPI: return text
        
        alt if error occurs
            HFAPI->>HFAPI: retry with backoff
        end
    end
    
    HFAPI-->>Decoder: return completions, timing, pricing
    Decoder-->>User: return results
```

Sources: [src/alpaca_eval/decoders/huggingface_api.py:16-79]()

### Key Features of API Integration

1. **Simplicity**:
   - No need to download models
   - Minimal configuration requirements

2. **Efficiency**:
   - Parallel processing with multiprocessing
   - Automatic retries with backoff for API rate limits

3. **Error Handling**:
   - Detailed error reporting
   - Automatic adjustment of parameters (e.g., reducing `max_new_tokens` if needed)

Sources: [src/alpaca_eval/decoders/huggingface_api.py:82-104]()

### Configuration Example for API Models

```yaml
guanaco-33b-api:
  prompt_template: "guanaco-7b/prompt.txt"
  fn_completions: "huggingface_api_completions"
  completions_kwargs:
    model_name: "timdettmers/guanaco-33b-merged"
    max_new_tokens: 256
    temperature: 0.7
    do_sample: True
    gpu: True
```

Sources: [src/alpaca_eval/models_configs/guanaco-33b-api/configs.yaml:1-9]()

## Common Configuration Parameters

Both integration methods share several configuration parameters:

| Parameter | Description | Applies To |
|-----------|-------------|------------|
| `model_name` | Hugging Face model ID or path | Local & API |
| `max_new_tokens` | Maximum number of tokens to generate | Local & API |
| `temperature` | Controls randomness (higher = more random) | Local & API |
| `do_sample` | Whether to use sampling vs. greedy decoding | Local & API |
| `top_p` | Nucleus sampling parameter | Local & API |
| `model_kwargs` | Additional parameters for model loading | Local only |
| `batch_size` | Number of prompts to process at once | Local only |
| `is_fast_tokenizer` | Whether to use fast tokenizer implementation | Local only |
| `adapters_name` | Name of PEFT adapter to load | Local only |
| `num_procs` | Number of parallel processes for API requests | API only |

Sources: [src/alpaca_eval/decoders/huggingface_local.py:28-39](), [src/alpaca_eval/decoders/huggingface_api.py:16-22]()

## Performance Considerations

### Local Model Performance

When using local models, consider the following:

1. **Memory Usage**:
   - Models are loaded into memory and may require significant GPU resources
   - The code logs memory usage: `Model memory: {model.get_memory_footprint() / 1e9} GB`

2. **Precision Options**:
   - Lower precision (e.g., bfloat16) reduces memory usage at slight accuracy cost
   - Falls back to CPU if CUDA is not available

3. **Batching Trade-offs**:
   - Larger batch sizes improve throughput but increase memory usage
   - BetterTransformer optimization only works with batch_size=1

Sources: [src/alpaca_eval/decoders/huggingface_local.py:81-107](), [src/alpaca_eval/decoders/huggingface_local.py:109-109]()

### API Performance

For API-based integration:

1. **Concurrency**:
   - Adjust `num_procs` based on your CPU cores and API rate limits
   - Default is 1 (sequential processing)

2. **Rate Limiting**:
   - The code includes automatic retry logic for rate limit errors
   - Waiting time between retries is configurable

3. **Token Limits**:
   - If `max_new_tokens` is too large, the API may reject the request
   - The code will automatically reduce `max_new_tokens` and retry

Sources: [src/alpaca_eval/decoders/huggingface_api.py:58-72](), [src/alpaca_eval/decoders/huggingface_api.py:82-104]()

## Implementation Details

Both integration methods follow a similar pattern:

1. Accept prompts and configuration parameters
2. Set up the model/client
3. Generate completions for each prompt
4. Return completions along with timing and pricing information

The local implementation uses the transformers library directly, while the API implementation uses the Hugging Face Hub's InferenceClient.

Sources: [src/alpaca_eval/decoders/huggingface_local.py:1-166](), [src/alpaca_eval/decoders/huggingface_api.py:1-105]()

---

# Page: VLLM Integration

# VLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [results/LMCocktail-10.7B-v1/model_outputs.json](results/LMCocktail-10.7B-v1/model_outputs.json)
- [results/phi-2/model_outputs.json](results/phi-2/model_outputs.json)
- [src/alpaca_eval/decoders/vllm_local.py](src/alpaca_eval/decoders/vllm_local.py)
- [src/alpaca_eval/models_configs/LMCocktail-10.7B-v1/configs.yaml](src/alpaca_eval/models_configs/LMCocktail-10.7B-v1/configs.yaml)
- [src/alpaca_eval/models_configs/LMCocktail-10.7B-v1/prompt.txt](src/alpaca_eval/models_configs/LMCocktail-10.7B-v1/prompt.txt)
- [src/alpaca_eval/models_configs/phi-2/configs.yaml](src/alpaca_eval/models_configs/phi-2/configs.yaml)
- [src/alpaca_eval/models_configs/phi-2/prompt.txt](src/alpaca_eval/models_configs/phi-2/prompt.txt)

</details>



This page documents the integration of VLLM (Very Large Language Model) within the AlpacaEval framework. VLLM is a high-throughput and memory-efficient inference engine that allows for faster text generation compared to traditional inference methods. This integration enables users to evaluate local models efficiently using the AlpacaEval system.

For information about other model interfaces, see [Model Interfaces](#4), and for specific details on the decoder system architecture, see [Decoder System](#4.1).

## 1. Overview

The VLLM integration provides a specialized decoder function that leverages the VLLM library to run language models locally with optimized performance. This feature is particularly useful for researchers who want to evaluate their own models or publicly available models without relying on external APIs.

```mermaid
flowchart TD
    subgraph "AlpacaEval Framework"
        get_fn_completions["get_fn_completions()"]
        vllm_local_completions["vllm_local_completions()"]
        get_fn_completions --> vllm_local_completions
    end

    subgraph "VLLM Library"
        LLM["VLLM LLM Class"]
        SamplingParams["SamplingParams"]
        vllm_local_completions --> LLM
        vllm_local_completions --> SamplingParams
    end

    subgraph "Model & Output"
        Model["HF Model (loaded by VLLM)"]
        Completions["Generated Completions"]
        LLM --> Model
        Model --> Completions
        Completions --> Return["Return to AlpacaEval"]
    end
```

Sources: [src/alpaca_eval/decoders/vllm_local.py:1-89]()

## 2. Implementation Details

The VLLM integration is implemented in the `vllm_local_completions` function, which serves as the interface between AlpacaEval and the VLLM library.

### 2.1 Function Architecture

```mermaid
flowchart TB
    Input["Input: prompts, model_name, parameters"] --> CheckModel{"Is model\nloaded?"}
    CheckModel -->|"No"| LoadModel["Load model with VLLM"]
    CheckModel -->|"Yes"| CheckSameModel{"Is it the\nsame model?"}
    CheckSameModel -->|"No"| UnloadModel["Unload existing model"] --> LoadModel
    CheckSameModel -->|"Yes"| FormatPrompts["Format prompts if needed"]
    LoadModel --> FormatPrompts
    FormatPrompts --> CreateParams["Create SamplingParams"]
    CreateParams --> Generate["Generate completions with VLLM"]
    Generate --> ExtractText["Extract completion text"]
    ExtractText --> Return["Return completions, pricing, timing"]
```

Sources: [src/alpaca_eval/decoders/vllm_local.py:21-88]()

### 2.2 Key Components

The function maintains global variables to keep track of the loaded model and tokenizer:

- `llm`: The VLLM model instance
- `llmModelName`: The name of the currently loaded model
- `tokenizer`: The tokenizer instance (only used with chat format)

When called, the function:

1. Checks if the requested model is already loaded
2. Loads the model using VLLM if needed
3. Converts prompts to chat format if required
4. Creates sampling parameters based on provided arguments
5. Generates completions using the VLLM engine
6. Returns the generated text along with metadata

Sources: [src/alpaca_eval/decoders/vllm_local.py:21-88]()

## 3. Configuration and Usage

To use VLLM with AlpacaEval, you need to specify it as the `fn_completions` option in your model configuration.

### 3.1 Model Configuration Example

Here's an example configuration for the Phi-2 model using VLLM:

```yaml
phi-2:
  prompt_template: "phi-2/prompt.txt"
  fn_completions: "vllm_local_completions"
  completions_kwargs:
    model_name: "microsoft/phi-2"
    model_kwargs:
      dtype: "float16"
      tensor_parallel_size: 1
      tokenizer_mode: "auto"
      trust_remote_code: True
    max_new_tokens: 2048
    temperature: 0.7
    top_p: 1.0
    use_beam_search: True
  pretty_name: "Phi 2"
  link: "https://huggingface.co/microsoft/phi-2"
```

Sources: [src/alpaca_eval/models_configs/phi-2/configs.yaml:1-16]()

### 3.2 Prompt Template

The prompt template defines how instructions are formatted for the model:

```
Instruct: {instruction}
Output:
```

Sources: [src/alpaca_eval/models_configs/phi-2/prompt.txt:1-2]()

### 3.3 Configuration Parameters

The `vllm_local_completions` function accepts several parameters to customize model loading and text generation:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model_name` | Name of the model (Hugging Face repository) | Required |
| `max_new_tokens` | Maximum number of tokens to generate | Required |
| `is_chatml_prompt` | Whether to convert prompts to chat format | `False` |
| `batch_size` | Batch size for generation | VLLM default (256) |
| `model_kwargs` | Additional arguments for VLLM LLM constructor | `{}` |
| *decoding_kwargs* | Additional parameters for SamplingParams | None |

Sources: [src/alpaca_eval/decoders/vllm_local.py:21-56]()

## 4. Advanced Configuration Options

### 4.1 Tensor Parallelism

For large models, you can enable tensor parallelism to distribute the model across multiple GPUs:

```yaml
LMCocktail-10.7B-v1:
  prompt_template: "LMCocktail-10.7B-v1/prompt.txt"
  fn_completions: "vllm_local_completions"
  completions_kwargs:
    model_name: "Yhyu13/LMCocktail-10.7B-v1"
    model_kwargs:
      dtype: 'float16'
      tensor_parallel_size: 2
    max_new_tokens: 2048
    temperature: 0.7
    top_p: 1.0
    use_beam_search: True
    length_penalty: 2.0
    earlth_stopping: True
```

Sources: [src/alpaca_eval/models_configs/LMCocktail-10.7B-v1/configs.yaml:1-16]()

### 4.2 Chat Format Support

For models that use chat templates, you can set `is_chatml_prompt=True` to automatically convert instructions to the appropriate chat format:

```mermaid
flowchart LR
    subgraph "Prompt Processing"
        InstructPrompt["Instruction Prompt"] --> IsChat{"is_chatml_prompt?"}
        IsChat -->|"Yes"| ConvertToChatML["Convert to ChatML format"]
        IsChat -->|"No"| UseAsIs["Use prompt as-is"]
        ConvertToChatML --> ApplyTemplate["Apply chat template"]
        ApplyTemplate --> ProcessedPrompt["Processed Prompt"]
        UseAsIs --> ProcessedPrompt
    end

    ProcessedPrompt --> VLLM["VLLM Generate"]
```

When enabled, the function converts the linear prompt to the ChatML format using the model's tokenizer and template.

Sources: [src/alpaca_eval/decoders/vllm_local.py:76-81]()

## 5. Performance and Optimization

VLLM provides several performance benefits over traditional inference methods:

1. **Continuous batching**: Efficiently processes multiple requests in a single forward pass
2. **PagedAttention**: Memory-efficient attention mechanism that reduces VRAM usage
3. **Tensor parallelism**: Distributes model across multiple GPUs

### 5.1 Memory Optimization

To optimize memory usage and performance:

- Use a lower precision data type (`float16` or `bfloat16`) when possible
- Adjust `tensor_parallel_size` based on available GPUs
- Set appropriate `max_new_tokens` to avoid generating unnecessarily long outputs

### 5.2 Timing and Metrics

The integration automatically measures and returns timing information for each generation:

```python
with utils.Timer() as t:
    outputs = llm.generate(prompts, sampling_params)
completions = [output.outputs[0].text for output in outputs]
price = [np.nan] * len(completions)  # Local models don't have pricing info
avg_time = [t.duration / len(prompts)] * len(completions)
```

Sources: [src/alpaca_eval/decoders/vllm_local.py:83-88]()

## 6. Example Usage

To evaluate a model using VLLM:

1. Create a configuration file for your model
2. Define a prompt template 
3. Run evaluation with AlpacaEval's CLI

For example:

```bash
alpaca_eval evaluate --model_configs phi-2
```

This will:
1. Load the phi-2 model using VLLM
2. Generate completions for the evaluation dataset
3. Score the completions against the reference outputs

## 7. Limitations and Considerations

- VLLM requires sufficient GPU memory for the model you're evaluating
- The initial model loading can take some time, especially for large models
- Not all model architectures are supported by VLLM
- Model is cached in memory between requests; switching between models requires reloading

Sources: [src/alpaca_eval/decoders/vllm_local.py:62-65]()

---

# Page: Other Model Integrations

# Other Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [results/cohere/model_outputs.json](results/cohere/model_outputs.json)
- [results/llama-2-70b-chat-hf/model_outputs.json](results/llama-2-70b-chat-hf/model_outputs.json)
- [src/alpaca_eval/decoders/cohere.py](src/alpaca_eval/decoders/cohere.py)
- [src/alpaca_eval/decoders/replicate.py](src/alpaca_eval/decoders/replicate.py)
- [src/alpaca_eval/evaluators_configs/cohere/configs.yaml](src/alpaca_eval/evaluators_configs/cohere/configs.yaml)
- [src/alpaca_eval/models_configs/claude-2/configs.yaml](src/alpaca_eval/models_configs/claude-2/configs.yaml)
- [src/alpaca_eval/models_configs/cohere/configs.yaml](src/alpaca_eval/models_configs/cohere/configs.yaml)
- [src/alpaca_eval/models_configs/cohere/prompt.txt](src/alpaca_eval/models_configs/cohere/prompt.txt)
- [src/alpaca_eval/models_configs/gpt4/configs.yaml](src/alpaca_eval/models_configs/gpt4/configs.yaml)
- [src/alpaca_eval/models_configs/llama-2-70b-chat-hf/configs.yaml](src/alpaca_eval/models_configs/llama-2-70b-chat-hf/configs.yaml)

</details>



This page documents the additional model integrations in AlpacaEval beyond the core integrations with OpenAI, Anthropic, Hugging Face, and VLLM. Specifically, it covers integrations with Replicate and Cohere, which allow AlpacaEval to work with a wider range of language models hosted on these platforms.

For information about other model integrations, see:
- [OpenAI & Anthropic Integration](#4.2)
- [Hugging Face Integration](#4.3)
- [VLLM Integration](#4.4)

## Replicate Integration

Replicate is a platform that hosts pre-trained models and makes them available through an API. AlpacaEval integrates with Replicate to support models like LLaMA-2-70B-Chat.

The integration is implemented through the `replicate_completions` function, which handles sending prompts to Replicate's API and processing the responses.

```mermaid
flowchart LR
    subgraph "AlpacaEval System"
        eval[Evaluation CLI]
        decoder_registry["get_fn_completions Registry"]
        replicate_fn["replicate_completions()"]
    end
    
    subgraph "External Service"
        replicate_api["Replicate API"]
        hosted_models["Hosted Models (e.g., LLaMA-2-70B)"]
    end
    
    eval -->|"Uses"| decoder_registry
    decoder_registry -->|"Dispatches to"| replicate_fn
    replicate_fn -->|"API Calls"| replicate_api
    replicate_api -->|"Runs"| hosted_models
    hosted_models -->|"Returns completion"| replicate_fn
```

### Configuration

To use a model hosted on Replicate, you need to create a configuration in the `models_configs` directory. The configuration specifies the model's prompt template, completion function, and any model-specific parameters.

Example configuration for LLaMA-2-70B-Chat:

```yaml
llama-2-70b-chat-hf:
  prompt_template: "llama-2-70b-chat-hf/prompt.txt"
  fn_completions: "replicate_completions"
  completions_kwargs:
    model_name: "replicate/llama70b-v2-chat:e951f18578850b652510200860fc4ea62b3b16fac280f83ff32282f87bbd2e48"
    max_length: 4096
    temperature: 0.7
    top_p: 1.0
  pretty_name: "LLaMA2 Chat 70B"
  link: "https://ai.meta.com/llama/"
```

Sources: [src/alpaca_eval/models_configs/llama-2-70b-chat-hf/configs.yaml:1-11]()

### Implementation Details

The Replicate integration is implemented in `replicate.py`. Key features include:

1. **Parallel Processing**: The integration supports processing multiple prompts in parallel using Python's multiprocessing.
2. **Model Selection**: You can specify which model to use via the `model_name` parameter.
3. **Decoding Parameters**: You can configure various decoding parameters like temperature and max_length.

```mermaid
sequenceDiagram
    participant User as "AlpacaEval CLI"
    participant Decoder as "replicate_completions()"
    participant Helper as "_replicate_completion_helper()"
    participant API as "Replicate API"

    User->>Decoder: prompts, model_name, decoding_kwargs
    Decoder->>Decoder: Start timer
    loop For each prompt in parallel
        Decoder->>Helper: prompt, model_name, **decoding_kwargs
        Helper->>API: run(model_name, input={"prompt": prompt, **decoding_kwargs})
        API-->>Helper: streamed tokens
        Helper->>Helper: Join tokens into completion
        Helper-->>Decoder: completion
    end
    Decoder->>Decoder: Stop timer
    Decoder->>Decoder: Calculate statistics
    Decoder-->>User: {completions, price_per_example, time_per_example}
```

Sources: [src/alpaca_eval/decoders/replicate.py:1-81]()

## Cohere Integration

Cohere provides state-of-the-art language models through an API. AlpacaEval integrates with Cohere to support models like Cohere Command.

The integration is implemented through the `cohere_completions` function, which handles sending prompts to Cohere's API and processing the responses.

```mermaid
flowchart LR
    subgraph "AlpacaEval System"
        eval[Evaluation CLI]
        decoder_registry["get_fn_completions Registry"]
        cohere_fn["cohere_completions()"]
    end
    
    subgraph "External Service"
        cohere_api["Cohere API"]
        cohere_models["Cohere Models (e.g., Command)"]
    end
    
    eval -->|"Uses"| decoder_registry
    decoder_registry -->|"Dispatches to"| cohere_fn
    cohere_fn -->|"API Calls"| cohere_api
    cohere_api -->|"Runs"| cohere_models
    cohere_models -->|"Returns completion"| cohere_fn
```

### Configuration

To use a Cohere model, you need to create a configuration in the `models_configs` directory. The configuration specifies the model's prompt template, completion function, and any model-specific parameters.

Example configuration for Cohere Command:

```yaml
cohere:
  prompt_template: "cohere/prompt.txt"  # empty
  fn_completions: "cohere_completions"
  completions_kwargs:
    model_name: "command-nightly"
    max_tokens: null  # up to EOS or context length
  pretty_name: "Cohere Command"
```

Sources: [src/alpaca_eval/models_configs/cohere/configs.yaml:1-7]()

### Implementation Details

The Cohere integration is implemented in `cohere.py`. Key features include:

1. **Parallel Processing**: The integration supports processing multiple prompts in parallel using Python's multiprocessing.
2. **Error Handling**: The integration includes retry logic to handle API errors.
3. **Pricing Calculation**: The integration calculates the price per example based on the number of tokens generated.

```mermaid
sequenceDiagram
    participant User as "AlpacaEval CLI"
    participant Decoder as "cohere_completions()"
    participant Helper as "_cohere_completion_helper()"
    participant API as "Cohere API"

    User->>Decoder: prompts, model_name, decoding_kwargs
    Decoder->>Decoder: Start timer
    loop For each prompt in parallel
        Decoder->>Helper: prompt, **kwargs
        Helper->>Helper: Initialize Cohere client
        loop For max_tries attempts
            Helper->>API: client.generate(prompt=prompt, return_likelihoods="ALL", **kwargs)
            alt API successful
                API-->>Helper: response
                Helper->>Helper: Extract text and token count
                Helper-->>Decoder: text, num_tokens
            else API error
                API-->>Helper: Error
                Helper->>Helper: Log error and retry
            end
        end
    end
    Decoder->>Decoder: Stop timer
    Decoder->>Decoder: Calculate price per example
    Decoder-->>User: {completions, price_per_example, time_per_example}
```

Sources: [src/alpaca_eval/decoders/cohere.py:1-102]()

## Integration Comparison

Here's a comparison of the key features of each integration:

| Feature | Replicate | Cohere |
|---------|-----------|--------|
| API Interface | replicate Python package | cohere Python package |
| Parallel Processing | Yes, configurable with `num_procs` | Yes, configurable with `num_procs` |
| Error Handling | Minimal | Robust with retries |
| Pricing Calculation | Not implemented (returns NaN) | Based on token count |
| Notable Models | LLaMA-2-70B-Chat | Cohere Command |

## Using Other Model Integrations in Evaluation

To use one of these integrations in AlpacaEval, you specify the model name when running the evaluation command:

```bash
python -m alpaca_eval.evaluate_from_model --model_name cohere
```

Or, to use a model hosted on Replicate:

```bash
python -m alpaca_eval.evaluate_from_model --model_name llama-2-70b-chat-hf
```

The system will:
1. Look up the model's configuration file
2. Use the specified `fn_completions` function (e.g., `cohere_completions` or `replicate_completions`)
3. Apply the prompt template to each instruction
4. Send the prompts to the API
5. Process and return the results for evaluation

## Common Implementation Patterns

Both the Replicate and Cohere integrations follow similar patterns:

1. **Function Structure**: Both provide a main function (`replicate_completions`, `cohere_completions`) that handles batches of prompts and a helper function for individual prompts.
2. **Parallel Processing**: Both use Python's multiprocessing to process multiple prompts in parallel.
3. **Timing and Statistics**: Both track the time taken and return statistics like time per example.
4. **Configuration**: Both are configured through YAML files in the `models_configs` directory.

This consistent approach makes it easy to add support for additional model providers by following the same pattern.

Sources: 
- [src/alpaca_eval/decoders/replicate.py:1-81]()
- [src/alpaca_eval/decoders/cohere.py:1-102]()
- [src/alpaca_eval/models_configs/llama-2-70b-chat-hf/configs.yaml:1-11]()
- [src/alpaca_eval/models_configs/cohere/configs.yaml:1-7]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [results/phi-2-dpo/model_outputs.json](results/phi-2-dpo/model_outputs.json)
- [src/alpaca_eval/models_configs/phi-2-dpo/configs.yaml](src/alpaca_eval/models_configs/phi-2-dpo/configs.yaml)
- [src/alpaca_eval/models_configs/phi-2-dpo/prompt.txt](src/alpaca_eval/models_configs/phi-2-dpo/prompt.txt)
- [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml](src/alpaca_eval/models_configs/phi-2-sft/configs.yaml)
- [src/alpaca_eval/models_configs/phi-2-sft/prompt.txt](src/alpaca_eval/models_configs/phi-2-sft/prompt.txt)

</details>



The Configuration System in AlpacaEval provides a flexible framework for defining how different language models are invoked, configured, and represented within the evaluation pipeline. This page explains the structure and usage of the configuration system, which primarily consists of YAML configuration files and associated templates that specify model parameters, prompt formatting, and inference settings.

For information about specific model integrations, see [Model Interfaces](#4) and [Decoder System](#4.1).

## Configuration Overview

The AlpacaEval configuration system uses a hierarchical file structure to organize model configurations, allowing researchers to easily add and modify models for evaluation.

```mermaid
flowchart TD
    subgraph "Configuration System"
        config_files["Model Config Files\n(configs.yaml)"]
        prompt_templates["Prompt Template Files\n(prompt.txt)"]
        config_parser["Configuration Parser"]
    end
    
    subgraph "Decoder System"
        decoder_selector["get_fn_completions"]
        model_invokers["Model-Specific Decoders"]
    end
    
    subgraph "Evaluation Pipeline"
        evaluator["Annotator System"]
        metrics["Metrics & Leaderboard"]
    end
    
    config_files --> config_parser
    prompt_templates --> config_parser
    config_parser --> decoder_selector
    decoder_selector --> model_invokers
    model_invokers --> evaluator
    evaluator --> metrics
```

Sources: [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:1-15](), [src/alpaca_eval/models_configs/phi-2-dpo/configs.yaml:1-15]()

## Configuration File Structure

Each model in AlpacaEval is defined through a configuration file (`configs.yaml`) located in a model-specific directory. These files contain all the parameters needed to instantiate and run the model for evaluation.

Here's the typical structure of a model configuration:

```mermaid
classDiagram
    class "Model Configuration" {
        String prompt_template
        String fn_completions
        Dict completions_kwargs
        String pretty_name
        String link
    }
    
    class "completions_kwargs" {
        String model_name
        Dict model_kwargs
        Int max_new_tokens
        Float temperature
        Float top_p
        Bool do_sample
    }
    
    "Model Configuration" --> "completions_kwargs" : contains
```

Sources: [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:1-15](), [src/alpaca_eval/models_configs/phi-2-dpo/configs.yaml:1-15]()

### Key Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `prompt_template` | Path to the text file containing the prompt template format |
| `fn_completions` | Name of the completions function to use (e.g., "huggingface_local_completions") |
| `completions_kwargs` | Dictionary of parameters passed to the completions function |
| `pretty_name` | Display name used in the leaderboard |
| `link` | URL to the model's documentation or source |

Within the `completions_kwargs` dictionary:

| Parameter | Description |
|-----------|-------------|
| `model_name` | Identifier or path to the model |
| `model_kwargs` | Additional model-specific parameters |
| `max_new_tokens` | Maximum number of tokens to generate |
| `temperature` | Controls randomness in generation (higher = more random) |
| `top_p` | Controls nucleus sampling (smaller value = less diverse outputs) |
| `do_sample` | Whether to use sampling instead of greedy decoding |

Sources: [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:1-15](), [src/alpaca_eval/models_configs/phi-2-dpo/configs.yaml:1-15]()

## Prompt Templates

Each model configuration references a prompt template file that defines how the instruction is formatted before being sent to the model. These templates are simple text files with placeholders for variables.

### Example Prompt Template

```
### Human: {instruction}

### Assistant:
```

This simple template formats the instruction as a conversation between a human and an assistant. The `{instruction}` placeholder is replaced with the actual instruction text during evaluation.

Sources: [src/alpaca_eval/models_configs/phi-2-sft/prompt.txt:1-3](), [src/alpaca_eval/models_configs/phi-2-dpo/prompt.txt:1-3]()

## Configuration to Model Flow

The following diagram illustrates how the configuration system connects to the actual model invocation process:

```mermaid
sequenceDiagram
    participant Evaluation as "Evaluation Command"
    participant ConfigLoader as "Configuration Loader"
    participant DecoderRegistry as "get_fn_completions"
    participant Decoder as "Model Decoder"
    participant Model as "Language Model"
    
    Evaluation->>ConfigLoader: Load model config
    ConfigLoader->>ConfigLoader: Parse configs.yaml
    ConfigLoader->>ConfigLoader: Load prompt template
    ConfigLoader->>DecoderRegistry: Request decoder function
    DecoderRegistry->>Decoder: Select appropriate decoder
    Evaluation->>Decoder: Generate completions
    Decoder->>Model: Format prompt & invoke model
    Model->>Decoder: Return raw completions
    Decoder->>Evaluation: Return formatted completions
```

Sources: [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:1-15](), [src/alpaca_eval/models_configs/phi-2-dpo/configs.yaml:1-15]()

## Example Configuration

Below is an example of a complete model configuration for the Phi-2 SFT model:

```yaml
phi-2-sft:
  prompt_template: "phi-2-sft/prompt.txt"
  fn_completions: "huggingface_local_completions"
  completions_kwargs:
    model_name: "lxuechen/phi-2-sft"
    model_kwargs:
      torch_dtype: 'bfloat16'
      trust_remote_code: True
    max_new_tokens: 1024
    temperature: 0.7
    top_p: 1.0
    do_sample: True
  pretty_name: "Phi-2 SFT"
  link: "https://huggingface.co/lxuechen/phi-2-sft"
```

This configuration specifies that:
1. The model uses the prompt template in "phi-2-sft/prompt.txt"
2. It uses the "huggingface_local_completions" function to generate completions
3. It loads the "lxuechen/phi-2-sft" model from Hugging Face
4. It uses bfloat16 precision and allows custom code execution
5. It generates up to 1024 tokens with temperature 0.7 and nucleus sampling
6. It's displayed as "Phi-2 SFT" in the leaderboard with a link to its Hugging Face page

Sources: [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:1-15]()

## Adding a New Model Configuration

To add a new model to AlpacaEval for evaluation, you need to:

1. Create a new subdirectory in `src/alpaca_eval/models_configs/` with your model's name
2. Create a `configs.yaml` file with your model's configuration
3. Create a `prompt.txt` file with your model's prompt template
4. Ensure the `fn_completions` parameter points to an existing decoder function that supports your model

For example, to add a new model called "my-model" that uses the OpenAI API:

```yaml
my-model:
  prompt_template: "my-model/prompt.txt"
  fn_completions: "openai_completions"
  completions_kwargs:
    model_name: "gpt-4"
    temperature: 0.7
    max_tokens: 1024
  pretty_name: "My Custom Model"
  link: "https://example.com/my-model"
```

Sources: [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:1-15](), [src/alpaca_eval/models_configs/phi-2-dpo/configs.yaml:1-15]()

## Integration with Evaluation Pipeline

The configuration system is a critical component that bridges model definitions to the actual evaluation process:

```mermaid
flowchart LR
    subgraph "User Interface"
        CLI["CLI Commands"]
    end
    
    subgraph "Configuration System"
        ModelConfig["Model Configs\n(configs.yaml)"]
        PromptTemplates["Prompt Templates\n(prompt.txt)"]
    end
    
    subgraph "Decoder System"
        GetFnCompletions["get_fn_completions()"]
        OpenAICompletions["openai_completions()"]
        HuggingFaceLocalCompletions["huggingface_local_completions()"]
        OtherDecoders["Other Decoders"]
    end
    
    subgraph "Evaluation System"
        Annotator["PairwiseAnnotator"]
        Metrics["Length-Controlled Win Rate"]
        Leaderboard["Leaderboard"]
    end
    
    CLI --> ModelConfig
    ModelConfig --> GetFnCompletions
    PromptTemplates --> GetFnCompletions
    GetFnCompletions --> OpenAICompletions
    GetFnCompletions --> HuggingFaceLocalCompletions
    GetFnCompletions --> OtherDecoders
    OpenAICompletions --> Annotator
    HuggingFaceLocalCompletions --> Annotator
    OtherDecoders --> Annotator
    Annotator --> Metrics
    Metrics --> Leaderboard
```

Sources: [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:1-15](), [src/alpaca_eval/models_configs/phi-2-dpo/configs.yaml:1-15]()

## Best Practices

When configuring models for evaluation:

1. **Parameter Consistency**: Use consistent parameters (temperature, max tokens) across similar models for fair comparison
2. **Prompt Templates**: Ensure prompt templates match the model's expected format
3. **Descriptive Names**: Use clear and descriptive model identifiers and pretty names
4. **Documentation**: Include links to model documentation for reproducibility
5. **Versioning**: Consider adding version information to model names if evaluating multiple versions

For more detailed information about configuring specific types of models, see [Model Configurations](#5.1) and [Evaluator Configurations](#5.2).

Sources: [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:1-15](), [src/alpaca_eval/models_configs/phi-2-dpo/configs.yaml:1-15]()

---

# Page: Model Configurations

# Model Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [results/Llama-3-Instruct-8B-SimPO/model_outputs.json](results/Llama-3-Instruct-8B-SimPO/model_outputs.json)
- [results/Llama-3-Instruct-8B-SimPO/weighted_alpaca_eval_gpt4_turbo/annotations.json](results/Llama-3-Instruct-8B-SimPO/weighted_alpaca_eval_gpt4_turbo/annotations.json)
- [results/phi-2-dpo/model_outputs.json](results/phi-2-dpo/model_outputs.json)
- [results/xwinlm-13b-v0.1/model_outputs.json](results/xwinlm-13b-v0.1/model_outputs.json)
- [results/xwinlm-70b-v0.1/model_outputs.json](results/xwinlm-70b-v0.1/model_outputs.json)
- [results/xwinlm-7b-v0.1/model_outputs.json](results/xwinlm-7b-v0.1/model_outputs.json)
- [src/alpaca_eval/models_configs/Llama-3-Instruct-8B-SimPO/configs.yaml](src/alpaca_eval/models_configs/Llama-3-Instruct-8B-SimPO/configs.yaml)
- [src/alpaca_eval/models_configs/Llama-3-Instruct-8B-SimPO/prompt.txt](src/alpaca_eval/models_configs/Llama-3-Instruct-8B-SimPO/prompt.txt)
- [src/alpaca_eval/models_configs/gemma-2-9b-it-DPO/configs.yaml](src/alpaca_eval/models_configs/gemma-2-9b-it-DPO/configs.yaml)
- [src/alpaca_eval/models_configs/gemma-2-9b-it-SimPO/configs.yaml](src/alpaca_eval/models_configs/gemma-2-9b-it-SimPO/configs.yaml)
- [src/alpaca_eval/models_configs/phi-2-dpo/configs.yaml](src/alpaca_eval/models_configs/phi-2-dpo/configs.yaml)
- [src/alpaca_eval/models_configs/phi-2-dpo/prompt.txt](src/alpaca_eval/models_configs/phi-2-dpo/prompt.txt)
- [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml](src/alpaca_eval/models_configs/phi-2-sft/configs.yaml)
- [src/alpaca_eval/models_configs/phi-2-sft/prompt.txt](src/alpaca_eval/models_configs/phi-2-sft/prompt.txt)
- [src/alpaca_eval/models_configs/xwinlm-13b-v0.1/configs.yaml](src/alpaca_eval/models_configs/xwinlm-13b-v0.1/configs.yaml)
- [src/alpaca_eval/models_configs/xwinlm-70b-v0.1/configs.yaml](src/alpaca_eval/models_configs/xwinlm-70b-v0.1/configs.yaml)
- [src/alpaca_eval/models_configs/xwinlm-7b-v0.1/configs.yaml](src/alpaca_eval/models_configs/xwinlm-7b-v0.1/configs.yaml)
- [src/alpaca_eval/models_configs/xwinlm-7b-v0.1/prompt.txt](src/alpaca_eval/models_configs/xwinlm-7b-v0.1/prompt.txt)

</details>



This document explains how models are configured in the AlpacaEval system. Model configurations specify how different language models connect to the system, including their prompt formatting, inference parameters, and display information. For information about configuring evaluation systems themselves, see [Evaluator Configurations](#5.2).

## Overview of Model Configurations

Model configurations in AlpacaEval are defined using YAML files that specify how to interact with different language models. These configurations control everything from how prompts are formatted to what parameters are used during inference.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        instruction["User Instruction"]
        output["Model Output"]
    end
    
    subgraph "Code Entity Space"
        config["configs.yaml"]
        promptTemplate["prompt.txt"]
        fnCompletions["get_fn_completions()"]
        decoders["Model-Specific Decoders"]
    end
    
    instruction --> promptTemplate
    promptTemplate --> config
    config --> fnCompletions
    fnCompletions --> decoders
    decoders --> output
    
    classDef natural fill:none,stroke:#333,stroke-width:1px;
    classDef code fill:none,stroke:#333,stroke-width:1px;
    class instruction,output natural;
    class config,promptTemplate,fnCompletions,decoders code;
```

Sources: 
- [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:1-15]()
- [src/alpaca_eval/models_configs/xwinlm-70b-v0.1/configs.yaml:1-13]()

## Configuration File Structure

Each model configuration is stored in a YAML file typically named `configs.yaml` within a model-specific directory under `src/alpaca_eval/models_configs/`. The configuration defines how AlpacaEval should interact with the model.

### Basic Configuration Structure

```yaml
model_name:
  prompt_template: "path/to/prompt.txt"
  fn_completions: "completion_function_name"
  completions_kwargs:
    # Model-specific parameters
  pretty_name: "Display Name"
  link: "https://link-to-model"
```

The essential fields in a model configuration are:

| Field | Description | Example |
|-------|-------------|---------|
| `prompt_template` | Path to the prompt template file | `"phi-2-sft/prompt.txt"` |
| `fn_completions` | Name of the function used to generate completions | `"huggingface_local_completions"` |
| `completions_kwargs` | Dictionary of parameters for the model | `model_name`, `temperature`, etc. |
| `pretty_name` | Human-readable name for display | `"Phi-2 SFT"` |
| `link` | URL to the model | `"https://huggingface.co/lxuechen/phi-2-sft"` |

Sources:
- [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:1-15]()
- [src/alpaca_eval/models_configs/xwinlm-70b-v0.1/configs.yaml:1-13]()
- [src/alpaca_eval/models_configs/gemma-2-9b-it-DPO/configs.yaml:1-17]()

## Detailed Example Configuration

Here's a detailed breakdown of a complete model configuration:

```mermaid
flowchart LR
    subgraph "Phi-2 SFT Configuration"
        direction TB
        rootConfig["phi-2-sft"]
        promptTemplate["prompt_template:\nphi-2-sft/prompt.txt"]
        fnCompletions["fn_completions:\nhuggingface_local_completions"]
        
        subgraph "completions_kwargs"
            modelName["model_name:\nlxuechen/phi-2-sft"]
            modelKwargs["model_kwargs:{...}"]
            maxNewTokens["max_new_tokens: 1024"]
            temperature["temperature: 0.7"]
            topP["top_p: 1.0"]
            doSample["do_sample: True"]
        end
        
        prettyName["pretty_name: Phi-2 SFT"]
        link["link: https://huggingface.co/lxuechen/phi-2-sft"]
        
        rootConfig --- promptTemplate
        rootConfig --- fnCompletions
        rootConfig --- completions_kwargs
        rootConfig --- prettyName
        rootConfig --- link
    end
```

Sources:
- [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:1-15]()

## Prompt Templates

Prompt templates define how instructions are formatted before being sent to the model. They are stored as text files and referenced in the configuration YAML.

### Example Prompt Templates

Different models require different prompt formats. Here are some examples:

#### Phi-2 Format
```
### Human: {instruction}

### Assistant:
```

#### XwinLM Format
```
A chat between a curious user and an artificial intelligence assistant. The assistant gives helpful, detailed, and polite answers to the user's questions. USER: {instruction} ASSISTANT:
```

#### LLaMA-3 Format
```
<|begin_of_text|><|start_header_id|>user<|end_header_id|>

{instruction}<|eot_id|><|start_header_id|>assistant<|end_header_id|>


```

The `{instruction}` placeholder is replaced with the actual user instruction during evaluation.

Sources:
- [src/alpaca_eval/models_configs/phi-2-sft/prompt.txt]()
- [src/alpaca_eval/models_configs/xwinlm-7b-v0.1/prompt.txt:1]()
- [src/alpaca_eval/models_configs/Llama-3-Instruct-8B-SimPO/prompt.txt:1-6]()

## Completion Functions

The `fn_completions` field specifies which decoder function to use for the model. AlpacaEval supports various model integrations through different completion functions.

```mermaid
flowchart TD
    subgraph "get_fn_completions"
        getFnCompletions["get_fn_completions()"]
    end
    
    subgraph "Local Model Decoders"
        hfLocal["huggingface_local_completions"]
        vllmLocal["vllm_local_completions"]
    end
    
    subgraph "API-Based Decoders"
        openai["openai_completions"]
        anthropic["anthropic_completions"]
        hfAPI["huggingface_api_completions"]
        cohere["cohere_completions"]
        replicate["replicate_completions"]
        bedrock["bedrock_anthropic_completions"]
    end
    
    getFnCompletions --> hfLocal
    getFnCompletions --> vllmLocal
    getFnCompletions --> openai
    getFnCompletions --> anthropic
    getFnCompletions --> hfAPI
    getFnCompletions --> cohere
    getFnCompletions --> replicate
    getFnCompletions --> bedrock
    
    classDef main fill:none,stroke:#333,stroke-width:1px;
    classDef local fill:none,stroke:#333,stroke-width:1px;
    classDef api fill:none,stroke:#333,stroke-width:1px;
    class getFnCompletions main;
    class hfLocal,vllmLocal local;
    class openai,anthropic,hfAPI,cohere,replicate,bedrock api;
```

Common completion functions include:

| Function Name | Description | Example Models |
|---------------|-------------|----------------|
| `huggingface_local_completions` | For running HuggingFace models locally | Phi-2, XwinLM |
| `vllm_local_completions` | For running models with VLLM acceleration | LLaMA-3, Gemma-2 |
| `openai_completions` | For OpenAI API access | GPT models |
| `anthropic_completions` | For Anthropic API access | Claude models |

Sources:
- [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:3]()
- [src/alpaca_eval/models_configs/xwinlm-70b-v0.1/configs.yaml:3]()
- [src/alpaca_eval/models_configs/Llama-3-Instruct-8B-SimPO/configs.yaml:14]()
- [src/alpaca_eval/models_configs/gemma-2-9b-it-DPO/configs.yaml:14]()

## Model-Specific Parameters

The `completions_kwargs` field contains model-specific parameters for inference. Common parameters include:

### Common Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `model_name` | Path or name of the model | `"lxuechen/phi-2-sft"` or `"./xwinlm-70b-v0.1"` |
| `max_new_tokens` | Maximum number of tokens to generate | `1024` or `4096` |
| `temperature` | Sampling temperature for generation | `0.7` |
| `top_p` | Top-p (nucleus) sampling parameter | `1.0` |
| `do_sample` | Whether to use sampling | `True` |

### Provider-Specific Parameters

Different model providers may require specific parameters:

#### HuggingFace Local Models
```yaml
model_kwargs:
  torch_dtype: 'bfloat16'
  trust_remote_code: True
```

#### VLLM Models
```yaml
batch_size: 900
model_kwargs:
  dtype: bfloat16
stop_token_ids:
  - 1
  - 107
```

Sources:
- [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:4-12]()
- [src/alpaca_eval/models_configs/xwinlm-70b-v0.1/configs.yaml:4-11]()
- [src/alpaca_eval/models_configs/Llama-3-Instruct-8B-SimPO/configs.yaml:2-13]()
- [src/alpaca_eval/models_configs/gemma-2-9b-it-DPO/configs.yaml:2-13]()

## Model Output Format

When a model is run through AlpacaEval, its outputs are stored in a standardized JSON format. Each output contains:

- The instruction (`instruction`)
- The model's response (`output`)
- The model's identifier (`generator`)
- The dataset name (`dataset`)

```json
{
  "dataset": "helpful_base",
  "instruction": "What are the names of some famous actors that started their careers on Broadway?",
  "output": "Many famous actors have started their careers on Broadway, and some of the most notable ones include:...",
  "generator": "xwinlm-13b-v0.1"
}
```

Sources:
- [results/xwinlm-13b-v0.1/model_outputs.json:1-7]()
- [results/xwinlm-70b-v0.1/model_outputs.json:1-7]()

## Adding a New Model

To add a new model to AlpacaEval, you need to:

1. Create a directory for the model under `src/alpaca_eval/models_configs/`
2. Create a `prompt.txt` file with the appropriate format
3. Create a `configs.yaml` file with the model configuration
4. Make sure the appropriate decoder function is specified

```mermaid
flowchart TD
    subgraph "Adding a New Model"
        direction LR
        addModel["Create model directory"]
        createPrompt["Create prompt.txt"]
        createConfig["Create configs.yaml"]
        testModel["Test model inference"]
        
        addModel --> createPrompt
        createPrompt --> createConfig
        createConfig --> testModel
    end
    
    subgraph "Required Configuration"
        modelName["Model name"]
        promptTemplate["prompt_template path"]
        fnCompletions["fn_completions function"]
        completionsKwargs["completions_kwargs parameters"]
        prettyName["pretty_name for display"]
        link["link to model"]
    end
    
    createConfig -.-> modelName
    createConfig -.-> promptTemplate
    createConfig -.-> fnCompletions
    createConfig -.-> completionsKwargs
    createConfig -.-> prettyName
    createConfig -.-> link
```

### Configuration Best Practices

1. Use existing models as templates for similar model types
2. Set appropriate `max_new_tokens` based on your evaluation needs
3. Choose the most efficient decoder for your model type
4. Use consistent naming conventions for directories and files
5. Test the configuration with a small set of examples before running full evaluations

Sources:
- [src/alpaca_eval/models_configs/phi-2-sft/configs.yaml:1-15]()
- [src/alpaca_eval/models_configs/xwinlm-70b-v0.1/configs.yaml:1-13]()

## Relationship to the Broader System

Model configurations are a key component of the AlpacaEval system, bridging between user instructions and the model inference pipeline.

```mermaid
flowchart TD
    subgraph "AlpacaEval System"
        direction TB
        cli["CLI Commands"]
        evaluator["Evaluation Pipeline"]
        modelConfigs["Model Configurations"]
        decoders["Decoder System"]
        metrics["Metrics & Leaderboard"]
        
        cli --> evaluator
        evaluator --> modelConfigs
        modelConfigs --> decoders
        decoders --> evaluator
        evaluator --> metrics
    end
```

The model configurations act as translators between the evaluation system and the actual model implementations, abstracting away the details of model-specific interactions.

Sources:
- System diagrams provided in the instructions

---

# Page: Evaluator Configurations

# Evaluator Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/alpaca_eval/evaluators_configs/README.md](src/alpaca_eval/evaluators_configs/README.md)
- [src/alpaca_eval/evaluators_configs/Self-taught-llama3.1-70B-dpo/config.yaml](src/alpaca_eval/evaluators_configs/Self-taught-llama3.1-70B-dpo/config.yaml)
- [src/alpaca_eval/evaluators_configs/Self-taught-llama3.1-70B-dpo/self_taught.txt](src/alpaca_eval/evaluators_configs/Self-taught-llama3.1-70B-dpo/self_taught.txt)
- [src/alpaca_eval/evaluators_configs/alpaca_eval_clf_cot_gpt4_turbo/configs.yaml](src/alpaca_eval/evaluators_configs/alpaca_eval_clf_cot_gpt4_turbo/configs.yaml)
- [src/alpaca_eval/evaluators_configs/alpaca_eval_cot_gpt4_turbo_fn/configs.yaml](src/alpaca_eval/evaluators_configs/alpaca_eval_cot_gpt4_turbo_fn/configs.yaml)
- [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml](src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml)
- [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/alpaca_eval_fn.txt](src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/alpaca_eval_fn.txt)
- [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/configs.yaml](src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/configs.yaml)
- [src/alpaca_eval/evaluators_configs/chatgpt_fn/basic_function_prompt.txt](src/alpaca_eval/evaluators_configs/chatgpt_fn/basic_function_prompt.txt)
- [src/alpaca_eval/evaluators_configs/chatgpt_fn/configs.yaml](src/alpaca_eval/evaluators_configs/chatgpt_fn/configs.yaml)
- [src/alpaca_eval/evaluators_configs/weighted_alpaca_eval_gpt-4o-mini-2024-07-18/configs.yaml](src/alpaca_eval/evaluators_configs/weighted_alpaca_eval_gpt-4o-mini-2024-07-18/configs.yaml)
- [src/alpaca_eval/leaderboards/evaluators/evaluators_leaderboard.csv](src/alpaca_eval/leaderboards/evaluators/evaluators_leaderboard.csv)

</details>



This document covers the configuration system for evaluators in the AlpacaEval framework. Evaluators are responsible for comparing and ranking language model outputs based on their quality. This page explains how to configure different evaluator types, their components, and performance characteristics. For information about configuring models themselves, see [Model Configurations](#5.1).

## Overview of Evaluator Configuration System

Evaluator configurations in AlpacaEval define how comparisons between model outputs are performed. Each evaluator is configured through a YAML file that specifies the prompt template, model used for evaluation, completion function, parsing logic, and other parameters that control the evaluation process.

```mermaid
flowchart TD
    subgraph "Evaluator Configuration Structure"
        A["Evaluator YAML Config"]
        B["Prompt Template File"]
        C["Completion Function"]
        D["Completion Parameters"]
        E["Parser Configuration"]
        F["Processor Configuration"]
        
        A -->|references| B
        A -->|specifies| C
        A -->|includes| D
        A -->|defines| E
        A -->|optional| F
    end
```

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml](), [src/alpaca_eval/evaluators_configs/README.md]()

## Evaluator Types

AlpacaEval supports several types of evaluators with different approaches to model output comparison:

```mermaid
flowchart TD
    subgraph "Evaluator Types"
        root["AlpacaEval Evaluators"]
        fn["Function-calling Evaluators"]
        cot["Chain-of-Thought Evaluators"]
        clf["Classifier Evaluators"]
        logprob["LogProb-based Evaluators"]
        local["Local LLM Evaluators"]
        
        root --> fn
        root --> cot
        root --> clf
        root --> logprob
        root --> local
        
        fn -->|"Examples"| fn1["alpaca_eval_gpt4_fn"]
        fn -->|"Examples"| fn2["chatgpt_fn"]
        cot -->|"Examples"| cot1["alpaca_eval_cot_gpt4_turbo_fn"]
        clf -->|"Examples"| clf1["alpaca_eval_clf_gpt4_turbo"]
        logprob -->|"Examples"| lp1["gpt4_turbo_logprob"]
        local -->|"Examples"| loc1["Self-taught-llama3.1-70B-dpo"]
    end
```

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml](), [src/alpaca_eval/evaluators_configs/alpaca_eval_cot_gpt4_turbo_fn/configs.yaml](), [src/alpaca_eval/evaluators_configs/Self-taught-llama3.1-70B-dpo/config.yaml](), [src/alpaca_eval/evaluators_configs/weighted_alpaca_eval_gpt-4o-mini-2024-07-18/configs.yaml]()

### Function-Calling Evaluators

Function-calling evaluators use OpenAI's function calling API to structure evaluator outputs. These evaluators provide a consistent format for returning preferences and rankings, which enhances reliability and parsing.

**Example Configuration:**

```yaml
alpaca_eval_gpt4_fn:
  prompt_template: "alpaca_eval_gpt4_fn/alpaca_eval_fn.txt"
  fn_completions: "openai_completions"
  completions_kwargs:
    model_name: "gpt-4"
    max_tokens: 100
    temperature: 0
    tool_choice:
      type: function
      function:
        name: "make_leaderboard"
    tools:
      - type: function
        function:
          name: "make_leaderboard"
          description: "Make a leaderboard of models given a list of the models ordered by the preference of their outputs."
          # Parameters configuration...
  fn_completion_parser: "pipeline_meta_parser"
  completion_parser_kwargs:
      parsers_to_kwargs:
        json_parser:
          annotation_key: "ordered_models"
        ranking_parser: {}
  batch_size: 1
```

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml](), [src/alpaca_eval/evaluators_configs/chatgpt_fn/configs.yaml]()

### Chain-of-Thought Evaluators

Chain-of-Thought (CoT) evaluators incorporate reasoning steps before making a judgment. This improves evaluation quality by encouraging the model to explain its reasoning process.

```yaml
# Key configuration additions for CoT evaluators
processors_to_kwargs:
  ChainOfThoughtProcessor: {}
```

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_cot_gpt4_turbo_fn/configs.yaml](), [src/alpaca_eval/evaluators_configs/alpaca_eval_clf_cot_gpt4_turbo/configs.yaml]()

### LogProb-based Evaluators

LogProb-based evaluators use token probability information to determine preferences, which can be more efficient than generating full textual evaluations.

```yaml
# Key configuration for logprob evaluators
fn_completion_parser: "logprob_parser"
completion_parser_kwargs:
  numerator_token: "m"
  denominator_tokens: ["m", "M"]
  is_binarize: false
completion_key: "completions_all"
```

Sources: [src/alpaca_eval/evaluators_configs/weighted_alpaca_eval_gpt-4o-mini-2024-07-18/configs.yaml]()

### Local LLM Evaluators

Local LLM evaluators use locally deployed models rather than API-based services. These often use VLLM for efficient inference.

```yaml
# Key configuration for local LLM evaluators
fn_completions: "vllm_local_completions"
completions_kwargs:
  model_name: "Self-taught-llama3.1-70B-dpo"
  model_kwargs:
    dtype: "half"
    tensor_parallel_size: 8
    enable_chunked_prefill: False
```

Sources: [src/alpaca_eval/evaluators_configs/Self-taught-llama3.1-70B-dpo/config.yaml]()

## Configuration Components

### Prompt Templates

Each evaluator uses a prompt template file that defines how model outputs are presented for comparison. The prompt template contains placeholders for the instruction and model outputs.

```mermaid
flowchart LR
    subgraph "Prompt Template System"
        A["Prompt Template File"]
        B["Instruction Placeholder {instruction}"]
        C["Output 1 Placeholder {output_1}"]
        D["Output 2 Placeholder {output_2}"]
        E["Model Reference Placeholders (m, M)"]
        
        A -->|contains| B
        A -->|contains| C
        A -->|contains| D
        A -->|contains| E
    end
```

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/alpaca_eval_fn.txt](), [src/alpaca_eval/evaluators_configs/chatgpt_fn/basic_function_prompt.txt](), [src/alpaca_eval/evaluators_configs/Self-taught-llama3.1-70B-dpo/self_taught.txt]()

### Completion Functions

The `fn_completions` field specifies which function to use for generating completions:

| Completion Function | Description |
|---------------------|-------------|
| `openai_completions` | Uses OpenAI API (GPT models) |
| `vllm_local_completions` | Uses locally deployed models with VLLM |
| `anthropic_completions` | Uses Anthropic API (Claude models) |
| `huggingface_api_completions` | Uses Hugging Face API |
| `huggingface_local_completions` | Uses locally deployed Hugging Face models |

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml](), [src/alpaca_eval/evaluators_configs/Self-taught-llama3.1-70B-dpo/config.yaml]()

### Completion Parameters

The `completions_kwargs` field configures parameters for the completion function, including:

- `model_name`: The model to use for evaluation
- `max_tokens`: Maximum output length
- `temperature`: Sampling temperature (usually 0 for deterministic output)
- Tool configuration (for function-calling evaluators)
- Model-specific parameters

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml](), [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/configs.yaml]()

### Parser Configuration

The parser configuration determines how the evaluator's output is interpreted:

- `fn_completion_parser`: Specifies the parsing function (e.g., `pipeline_meta_parser`, `regex_parser`, `logprob_parser`)
- `completion_parser_kwargs`: Configuration for the parser

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml](), [src/alpaca_eval/evaluators_configs/Self-taught-llama3.1-70B-dpo/config.yaml](), [src/alpaca_eval/evaluators_configs/weighted_alpaca_eval_gpt-4o-mini-2024-07-18/configs.yaml]()

## Evaluation Process Flow

The following diagram illustrates how evaluator configurations are used in the evaluation process:

```mermaid
flowchart TD
    subgraph "Evaluation Process Flow"
        A["Input Data\n(Instruction + Model Outputs)"]
        B["Load Evaluator Configuration"]
        C["Generate Prompt from Template"]
        D["Call Completion Function"]
        E["Parse Evaluator Output"]
        F["Return Comparison Result"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        
        B1["Select Completion Function"] --> D
        B2["Apply Completion Parameters"] --> D
        B3["Load Parser Configuration"] --> E
        
        B --> B1
        B --> B2
        B --> B3
    end
```

Sources: [src/alpaca_eval/evaluators_configs/README.md](), [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml]()

## Evaluator Performance Comparison

AlpacaEval maintains a leaderboard of evaluators with performance metrics to help users select the most appropriate evaluator for their needs:

| Metric | Description |
|--------|-------------|
| Human agreement | Percentage of judgments that match human evaluators |
| Price | Cost per 1000 evaluations in USD |
| Time | Seconds required for 1000 evaluations |
| Spearman/Pearson corr. | Correlation with human evaluations |
| Bias | Systematic error in evaluations |
| Variance | Inconsistency in evaluations |
| Proba. prefer longer | Likelihood of preferring longer responses |
| Proba. prefer lists | Likelihood of preferring responses with lists |

The current top-performing evaluators (as of the snapshot) include:
1. `alpaca_eval_gpt4_fn` (71.0% human agreement)
2. `improved_aviary_gpt4` (69.8% human agreement)
3. `alpaca_eval_gpt4` (69.2% human agreement)

Sources: [src/alpaca_eval/leaderboards/evaluators/evaluators_leaderboard.csv](), [src/alpaca_eval/evaluators_configs/README.md]()

## Best Practices for Evaluator Configuration

When configuring evaluators, consider the following best practices:

1. **Choose the right evaluator type**:
   - Function-calling evaluators provide more structured outputs
   - CoT evaluators may provide more thoughtful comparisons
   - LogProb evaluators are typically faster and cheaper

2. **Balance quality and cost**:
   - GPT-4 based evaluators have higher human agreement but cost more
   - GPT-3.5 (ChatGPT) based evaluators are more affordable but less accurate

3. **Consider biases**:
   - Some evaluators have stronger preferences for longer outputs or lists
   - Use length-controlled metrics when comparing models with different output length tendencies

4. **Use appropriate batch sizes**:
   - Smaller batch sizes may be more reliable for complex comparisons
   - Larger batch sizes can improve throughput

Sources: [src/alpaca_eval/leaderboards/evaluators/evaluators_leaderboard.csv](), [src/alpaca_eval/evaluators_configs/README.md]()

## Directory Structure for Evaluator Configurations

Evaluator configurations follow a consistent structure in the codebase:

```mermaid
flowchart TD
    subgraph "Evaluator Configuration Directory Structure"
        A["src/alpaca_eval/evaluators_configs/"]
        B["evaluator_name/"]
        C["configs.yaml"]
        D["prompt_template.txt"]
        E["annotations_seed{seed}_configs.json"]
        
        A -->|contains| B
        B -->|contains| C
        B -->|contains| D
        B -->|generates| E
    end
```

When an evaluator is used, annotations are cached in `annotations_seed{seed}_configs.json` files to avoid rerunning evaluations, making the process faster, cheaper, and more reproducible.

Sources: [src/alpaca_eval/evaluators_configs/README.md]()

---

# Page: Function Calling Evaluators

# Function Calling Evaluators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/alpaca_eval/evaluators_configs/alpaca_eval_clf_cot_gpt4_turbo/configs.yaml](src/alpaca_eval/evaluators_configs/alpaca_eval_clf_cot_gpt4_turbo/configs.yaml)
- [src/alpaca_eval/evaluators_configs/alpaca_eval_cot_gpt4_turbo_fn/configs.yaml](src/alpaca_eval/evaluators_configs/alpaca_eval_cot_gpt4_turbo_fn/configs.yaml)
- [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml](src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml)
- [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/alpaca_eval_fn.txt](src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/alpaca_eval_fn.txt)
- [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/configs.yaml](src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/configs.yaml)
- [src/alpaca_eval/evaluators_configs/chatgpt_fn/basic_function_prompt.txt](src/alpaca_eval/evaluators_configs/chatgpt_fn/basic_function_prompt.txt)
- [src/alpaca_eval/evaluators_configs/chatgpt_fn/configs.yaml](src/alpaca_eval/evaluators_configs/chatgpt_fn/configs.yaml)

</details>



## Purpose and Overview

This document describes the Function Calling Evaluators in AlpacaEval, which are specialized evaluators that leverage OpenAI's function calling capabilities to produce structured, consistent evaluation results. Function calling allows the evaluator models to return data in a predefined schema format, making the evaluation process more reliable and the outputs easier to parse.

For information about general evaluator configurations, see [Evaluator Configurations](#5.2).

## Architecture and Components

Function calling evaluators extend the standard evaluators by adding structured output schemas. Instead of free-form text, the LLM evaluator is constrained to return a specific JSON structure that can be reliably parsed.

```mermaid
flowchart TD
    subgraph "Function Calling Evaluator System"
        A["Prompt Template"] -->|"Formats evaluation task"| B["Function Calling LLM"]
        B -->|"Structured JSON response"| C["Function Parser"]
        C -->|"Extracted preferences"| D["Metrics Calculator"]
        
        subgraph "Function Definition"
            E["Schema"] -->|"Defines output format"| B
            F["Parameter Types"] -->|"Constrains response"| E
        end
    end
```

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml:7-36](), [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/configs.yaml:7-36]()

## Available Function Calling Evaluators

AlpacaEval includes several function calling evaluators, each with different capabilities:

| Evaluator Name | Base Model | Function | Purpose |
|----------------|------------|----------|---------|
| `alpaca_eval_gpt4_fn` | GPT-4 | `make_leaderboard` | Full ranking of multiple outputs |
| `alpaca_eval_gpt4_turbo_fn` | GPT-4 Turbo | `make_partial_leaderboard` | Ranking with focus on specific models |
| `chatgpt_fn` | GPT-3.5 Turbo | `print_best_model` | Simple binary comparison |
| `alpaca_eval_cot_gpt4_turbo_fn` | GPT-4 Turbo | `make_partial_leaderboard` | Ranking with chain-of-thought explanation |

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml:1-43](), [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/configs.yaml:1-44](), [src/alpaca_eval/evaluators_configs/chatgpt_fn/configs.yaml:1-30](), [src/alpaca_eval/evaluators_configs/alpaca_eval_cot_gpt4_turbo_fn/configs.yaml:1-49]()

## Function Schemas and Data Flow

Each function calling evaluator defines a specific schema that the LLM must follow when providing evaluations. This converts the natural language evaluation into structured data.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        A["Instruction"] --> B["Model Outputs"]
        B --> C["Evaluator Prompt"]
    end
    
    subgraph "Function Call Interface"
        C --> D["OpenAI Function Call API"]
        E["Function Schema Definition"] --> D
    end
    
    subgraph "Structured Data Space"
        D --> F["JSON Response"]
        F --> G["Parsed Rankings"]
        G --> H["Final Metrics"]
    end
```

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml:11-36](), [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/configs.yaml:11-36](), [src/alpaca_eval/evaluators_configs/chatgpt_fn/configs.yaml:11-25]()

## Detailed Function Schemas

### `make_leaderboard` and `make_partial_leaderboard`

These functions require the LLM to return an array of models ordered by preference:

```json
{
  "ordered_models": [
    {
      "model": "model_name",
      "rank": 1
    },
    ...
  ]
}
```

For the Chain of Thought version, an additional explanation field is required:

```json
{
  "concise_explanation": "Reasoning for the ranking...",
  "ordered_models": [
    ...
  ]
}
```

### `print_best_model`

A simpler schema for binary comparisons:

```json
{
  "best_output": "Output (a)"  // or "Output (b)"
}
```

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml:18-36](), [src/alpaca_eval/evaluators_configs/alpaca_eval_cot_gpt4_turbo_fn/configs.yaml:18-39](), [src/alpaca_eval/evaluators_configs/chatgpt_fn/configs.yaml:18-25]()

## Implementation and Configuration

The function calling evaluators are configured through YAML files that specify:

1. The prompt template to use
2. The completion function (`openai_completions`)
3. Model parameters (name, tokens, temperature)
4. Function schema definition
5. Parser configuration

```mermaid
classDiagram
    class "FunctionCallingEvaluator" {
        prompt_template: String
        fn_completions: String
        completions_kwargs: Dict
        fn_completion_parser: String
        completion_parser_kwargs: Dict
        batch_size: Int
    }
    
    class "CompletionsKwargs" {
        model_name: String
        max_tokens: Int
        temperature: Float
        tool_choice: Dict
        tools: List
    }
    
    class "ParserKwargs" {
        parsers_to_kwargs: Dict
    }
    
    "FunctionCallingEvaluator" --> "CompletionsKwargs"
    "FunctionCallingEvaluator" --> "ParserKwargs"
```

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml:1-43](), [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/configs.yaml:1-44]()

## Parsers

The function calling evaluators use specialized parsers to extract structured data from the LLM responses:

1. **`pipeline_meta_parser`**: Applies multiple parsers in sequence
   - **`json_parser`**: Extracts JSON data from the response
   - **`ranking_parser`**: Converts the extracted data into rankings

2. For simpler evaluators, regex-based parsers match specific output patterns:
   ```
   outputs_to_match:
     1: '(?i)output \(a\)'
     2: '(?i)output \(b\)'
   ```

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_fn/configs.yaml:37-42](), [src/alpaca_eval/evaluators_configs/chatgpt_fn/configs.yaml:26-29]()

## Prompt Templates

The prompts are carefully designed to guide the LLM in using the function calling interface. They typically:

1. Establish the task (evaluating model outputs)
2. Provide the instruction/prompt that was given to the models
3. Present the outputs to be compared
4. Specify the evaluation criteria
5. Request the response in the required format

The templates are stored as text files and referenced in the configuration:

- Complex evaluator: [src/alpaca_eval/evaluators_configs/alpaca_eval_gpt4_turbo_fn/alpaca_eval_fn.txt:1-35]()
- Simple binary evaluator: [src/alpaca_eval/evaluators_configs/chatgpt_fn/basic_function_prompt.txt:1-35]()

## Chain of Thought Integration

The `alpaca_eval_cot_gpt4_turbo_fn` evaluator extends the function calling system with chain-of-thought reasoning. This adds:

1. An additional field in the function schema for explanations
2. A `ChainOfThoughtProcessor` that processes the explanations
3. Higher token limits to accommodate the reasoning

This approach improves transparency in the evaluation process by capturing the LLM's reasoning.

Sources: [src/alpaca_eval/evaluators_configs/alpaca_eval_cot_gpt4_turbo_fn/configs.yaml:21-49]()

## Advantages Over Traditional Evaluators

Function calling evaluators offer several advantages:

1. **Structured Output**: Guaranteed JSON-formatted responses
2. **Reliability**: Reduced parsing errors and hallucinations
3. **Consistency**: Standardized response format
4. **Flexibility**: Schema can be adapted for different evaluation tasks
5. **Transparency**: Can include reasoning alongside rankings (in CoT variants)

This makes them particularly valuable for automated evaluation pipelines where consistent, machine-readable output is essential.

---

# Page: Development & Deployment

# Development & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration_tests.yml](.github/workflows/integration_tests.yml)
- [.github/workflows/set_version.py](.github/workflows/set_version.py)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.github/workflows/update_pypi.yml](.github/workflows/update_pypi.yml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/alpaca_eval/decoders/__init__.py](src/alpaca_eval/decoders/__init__.py)
- [src/alpaca_eval/decoders/bedrock_anthropic.py](src/alpaca_eval/decoders/bedrock_anthropic.py)
- [tests/integration_tests/test_decoders_integration.py](tests/integration_tests/test_decoders_integration.py)

</details>



This document serves as a comprehensive guide for developers working on the AlpacaEval project. It covers setting up a development environment, understanding the system architecture, contributing new functionality, testing processes, and deploying new releases. For information about using AlpacaEval for model evaluation, see [Examples & Usage](#8).

## Development Environment Setup

### Installation Options

AlpacaEval uses a modular dependency system to minimize unnecessary installations. There are several installation options depending on your development needs:

```bash
# Basic installation (core functionality only)
pip install -e .

# Development installation (includes testing tools, linting, etc.)
pip install -e .[dev]

# Complete installation (all dependencies)
pip install -e .[all]

# API-only installation (for working with remote models)
pip install -e .[api]

# Local models installation (for running models locally)
pip install -e .[local]
```

The package uses Python 3.10 or higher as specified in [setup.py:71](). Different dependency groups are defined as follows:

| Group | Purpose | Key Dependencies |
|-------|---------|------------------|
| Core | Basic functionality | datasets, openai, pandas, tiktoken, fire, scipy |
| dev | Development tools | pre-commit, black, isort, pytest |
| analysis | Data visualization | seaborn, matplotlib, jupyterlab |
| local | Local model inference | transformers, torch, vllm, peft |
| api | API integrations | anthropic, cohere, replicate, boto3 |

Sources: [setup.py:14-43](), [setup.py:52-69](), [requirements.txt:1-9]()

### Development Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Setup Environment"]
    C --> D["Install Dependencies"]
    D --> E["Create Feature Branch"]
    E --> F["Implement Changes"]
    F --> G["Run Tests"]
    G --> |"Tests Pass"| H["Create Pull Request"]
    G --> |"Tests Fail"| F
    H --> I["Code Review"]
    I --> |"Approved"| J["Merge to Main"]
    I --> |"Changes Requested"| F
    J --> K["Release"]
```

Sources: [.github/workflows/unit_tests.yml:1-35]()

## Adding New Model Integrations

AlpacaEval is designed to be extended with new model integrations. The decoder system uses a registry pattern to manage different model completion functions.

### Decoder Architecture

```mermaid
classDiagram
    class "get_fn_completions()" {
        +Returns completion function based on name
        +Handles import errors
        +Provides helpful error messages
    }
    
    class "BaseDecoder" {
        <<interface>>
        +completions(prompts, **kwargs): dict
    }
    
    class "openai_completions()" {
        +Implements OpenAI API
    }
    
    class "anthropic_completions()" {
        +Implements Anthropic API
    }
    
    class "huggingface_local_completions()" {
        +Implements HuggingFace local
    }
    
    class "vllm_local_completions()" {
        +Implements VLLM local
    }
    
    class "YourNewDecoder()" {
        +Implement your new model
    }
    
    "get_fn_completions()" --> "openai_completions()"
    "get_fn_completions()" --> "anthropic_completions()" 
    "get_fn_completions()" --> "huggingface_local_completions()"
    "get_fn_completions()" --> "vllm_local_completions()"
    "get_fn_completions()" --> "YourNewDecoder()"
    
    "BaseDecoder" <|.. "openai_completions()"
    "BaseDecoder" <|.. "anthropic_completions()"
    "BaseDecoder" <|.. "huggingface_local_completions()" 
    "BaseDecoder" <|.. "vllm_local_completions()"
    "BaseDecoder" <|.. "YourNewDecoder()"
```

Sources: [src/alpaca_eval/decoders/__init__.py:1-116]()

### Adding a New Decoder

To add a new model integration, follow these steps:

1. Create a new Python file in the `src/alpaca_eval/decoders/` directory
2. Implement a completion function that takes prompts and returns a dictionary with completions
3. Add the new function to the `get_fn_completions` registry

Example decoder implementation pattern (based on the [bedrock_anthropic.py](src/alpaca_eval/decoders/bedrock_anthropic.py) decoder):

```python
def your_model_completions(
    prompts: Sequence[str],
    max_tokens: int = 2048,
    model_name: str = "your-model-name",
    num_procs: int = 3,
    **decoding_kwargs,
) -> dict[str, list]:
    """
    Decode with Your Model API.
    
    Parameters
    ----------
    prompts : list of str
        Prompts to get completions for.
    
    model_name : str, optional
        Name of the model to use.
        
    ... other parameters ...
    
    Returns
    -------
    dict with keys:
        - completions: list of generation outputs
        - price_per_example: list of costs
        - time_per_example: list of generation times
    """
    # Implementation details
    # ...
    
    return dict(
        completions=completions, 
        price_per_example=prices, 
        time_per_example=times
    )
```

Then add your decoder to the registry in `get_fn_completions`:

```python
elif name == "your_model_completions":
    try:
        from .your_model import your_model_completions
    except ImportError as e:
        packages = ["required-package"]
        logging.exception(f"You need {packages} to use your_model_completions. Error:")
        raise e
    
    return your_model_completions
```

Sources: [src/alpaca_eval/decoders/__init__.py:5-116](), [src/alpaca_eval/decoders/bedrock_anthropic.py:1-123]()

## Testing

AlpacaEval uses pytest for both unit and integration testing. The repository has a structured approach to testing with separate workflows for different types of tests.

### Testing Structure

```mermaid
graph TD
    subgraph "Test Types"
        A["Unit Tests"]
        B["Integration Tests"]
        C["Doctests"]
    end
    
    subgraph "CI Pipeline"
        D["GitHub Actions"]
        E["Unit Test Workflow"]
        F["Integration Test Workflow"]
    end
    
    subgraph "Local Testing"
        G["pytest"]
        H["pytest --slow"]
        I["pytest --doctest-modules"]
    end
    
    A --> E
    B --> F
    C --> E
    
    E --> D
    F --> D
    
    G --> A
    H --> B
    I --> C
```

Sources: [.github/workflows/unit_tests.yml:1-35](), [.github/workflows/integration_tests.yml:1-33](), [tests/integration_tests/test_decoders_integration.py:1-86]()

### Running Tests Locally

To run the different test suites locally:

```bash
# Run unit tests only
pytest tests/ --ignore=tests/integration_tests

# Run integration tests (requires API keys)
pytest --slow tests/integration_tests

# Run doctests
pytest --doctest-modules --ignore=src/alpaca_eval/decoders src/alpaca_eval/
```

Integration tests require API keys for various services (OpenAI, Anthropic, etc.) set as environment variables. These tests are marked with `@pytest.mark.slow` to avoid running them during regular development.

Sources: [.github/workflows/unit_tests.yml:30-35](), [.github/workflows/integration_tests.yml:23-33](), [tests/integration_tests/test_decoders_integration.py:22-85]()

## Deployment Process

AlpacaEval uses GitHub Actions for automated deployment to PyPI. The process involves versioning, tagging, and publishing.

### Release Workflow

```mermaid
stateDiagram-v2
    [*] --> TriggerRelease
    TriggerRelease --> UpdateVersion: Manual trigger with version
    UpdateVersion --> CommitVersionChange: set_version.py
    CommitVersionChange --> CreateGitTag: "v{version}"
    CreateGitTag --> CreateGitHubRelease
    CreateGitHubRelease --> BuildPackage: Python build
    BuildPackage --> PublishToPyPI: twine upload
    PublishToPyPI --> [*]
```

Sources: [.github/workflows/update_pypi.yml:1-72](), [.github/workflows/set_version.py:1-25]()

### Version Management

Versions are managed in the `src/alpaca_eval/__init__.py` file. The CI/CD pipeline updates this file automatically when a new release is triggered. The version number follows semantic versioning (MAJOR.MINOR.PATCH).

To trigger a new release:

1. Go to the GitHub repository
2. Click on "Actions"
3. Select the "Python package release" workflow
4. Click "Run workflow"
5. Enter the new version number (e.g., "1.2.3")
6. Click "Run workflow"

The workflow will:
1. Update the version in `__init__.py`
2. Commit and push the change
3. Create a Git tag for the version
4. Create a GitHub release
5. Build and publish the package to PyPI

Sources: [.github/workflows/update_pypi.yml:1-72](), [.github/workflows/set_version.py:1-25]()

## Continuous Integration

AlpacaEval uses GitHub Actions for CI/CD. There are several workflows:

1. **Unit Tests**: Run on every push to main and pull requests
2. **Integration Tests**: Run manually (requires API keys)
3. **PyPI Release**: Run manually to release new versions

These workflows ensure code quality and automate the deployment process.

### Unit Test Workflow

The unit test workflow runs on every push to main and pull request. It:
1. Sets up Python 3.10
2. Installs all dependencies
3. Runs pytest on all non-integration tests
4. Runs doctests on the codebase

Sources: [.github/workflows/unit_tests.yml:1-35]()

### Integration Test Workflow

The integration test workflow can be triggered manually. It:
1. Sets up Python 3.10
2. Installs all dependencies
3. Runs pytest on integration tests with API credentials

Sources: [.github/workflows/integration_tests.yml:1-33]()

## Best Practices

### Code Style

- Use black for code formatting
- Use isort for import sorting
- Follow PEP 8 guidelines for naming and style

### Documentation

- Document all public functions and classes with docstrings
- Use NumPy docstring format
- Include examples in docstrings where appropriate
- Keep the README.md up to date

### Pull Requests

- Create feature branches for new work
- Write descriptive commit messages
- Ensure all tests pass before submitting
- Link to relevant issues
- Request reviews from appropriate team members

Sources: [setup.py:14-19]()

---

# Page: Examples & Usage

# Examples & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [pytest.ini](pytest.ini)
- [results/Qwen1.5-72B-Chat/model_outputs.json](results/Qwen1.5-72B-Chat/model_outputs.json)
- [results/Qwen1.5-72B-Chat/weighted_alpaca_eval_gpt4_turbo/annotations.json](results/Qwen1.5-72B-Chat/weighted_alpaca_eval_gpt4_turbo/annotations.json)
- [results/Snorkel-Mistral-PairRM-DPO-best-of-16/model_outputs.json](results/Snorkel-Mistral-PairRM-DPO-best-of-16/model_outputs.json)
- [results/Snorkel-Mistral-PairRM-DPO-best-of-16/weighted_alpaca_eval_gpt4_turbo/annotations.json](results/Snorkel-Mistral-PairRM-DPO-best-of-16/weighted_alpaca_eval_gpt4_turbo/annotations.json)
- [results/Snorkel-Mistral-PairRM-DPO/model_outputs.json](results/Snorkel-Mistral-PairRM-DPO/model_outputs.json)
- [results/Snorkel-Mistral-PairRM-DPO/weighted_alpaca_eval_gpt4_turbo/annotations.json](results/Snorkel-Mistral-PairRM-DPO/weighted_alpaca_eval_gpt4_turbo/annotations.json)
- [results/gpt4_gamed/model_outputs.json](results/gpt4_gamed/model_outputs.json)
- [results/gpt4_gamed/weighted_alpaca_eval_gpt4_turbo/annotations.json](results/gpt4_gamed/weighted_alpaca_eval_gpt4_turbo/annotations.json)
- [results/phi-2-sft/alpaca_eval_gpt4/annotations.json](results/phi-2-sft/alpaca_eval_gpt4/annotations.json)
- [src/alpaca_eval/__init__.py](src/alpaca_eval/__init__.py)
- [src/alpaca_eval/annotators/__init__.py](src/alpaca_eval/annotators/__init__.py)
- [src/alpaca_eval/annotators/base.py](src/alpaca_eval/annotators/base.py)
- [src/alpaca_eval/annotators/pairwise_evaluator.py](src/alpaca_eval/annotators/pairwise_evaluator.py)
- [src/alpaca_eval/completion_parsers.py](src/alpaca_eval/completion_parsers.py)
- [src/alpaca_eval/decoders/cache.py](src/alpaca_eval/decoders/cache.py)
- [src/alpaca_eval/decoders/test.py](src/alpaca_eval/decoders/test.py)
- [src/alpaca_eval/main.py](src/alpaca_eval/main.py)
- [src/alpaca_eval/models_configs/Qwen1.5-72B-Chat/configs.yaml](src/alpaca_eval/models_configs/Qwen1.5-72B-Chat/configs.yaml)
- [src/alpaca_eval/models_configs/Qwen1.5-72B-Chat/prompt.txt](src/alpaca_eval/models_configs/Qwen1.5-72B-Chat/prompt.txt)
- [src/alpaca_eval/models_configs/Snorkel-Mistral-PairRM-DPO-best-of-16/configs.yaml](src/alpaca_eval/models_configs/Snorkel-Mistral-PairRM-DPO-best-of-16/configs.yaml)
- [src/alpaca_eval/models_configs/Snorkel-Mistral-PairRM-DPO-best-of-16/prompt.txt](src/alpaca_eval/models_configs/Snorkel-Mistral-PairRM-DPO-best-of-16/prompt.txt)
- [src/alpaca_eval/models_configs/Snorkel-Mistral-PairRM-DPO/configs.yaml](src/alpaca_eval/models_configs/Snorkel-Mistral-PairRM-DPO/configs.yaml)
- [src/alpaca_eval/models_configs/Snorkel-Mistral-PairRM-DPO/prompt.txt](src/alpaca_eval/models_configs/Snorkel-Mistral-PairRM-DPO/prompt.txt)
- [src/alpaca_eval/models_configs/gpt4_gamed/configs.yaml](src/alpaca_eval/models_configs/gpt4_gamed/configs.yaml)
- [src/alpaca_eval/processors.py](src/alpaca_eval/processors.py)
- [src/alpaca_eval/utils.py](src/alpaca_eval/utils.py)
- [tests/integration_tests/test_example_integration.py](tests/integration_tests/test_example_integration.py)
- [tests/test_pairwise_evaluator.py](tests/test_pairwise_evaluator.py)

</details>



This page provides practical examples and usage patterns for AlpacaEval, a framework for automatically evaluating language models on instruction-following tasks. It demonstrates how to use the CLI and Python API to evaluate models, create leaderboards, and analyze results. For details about the underlying evaluation system, see [Core Evaluation System](#2).

## Quick Start Examples

The simplest way to use AlpacaEval is through the command-line interface with pre-generated model outputs.

### Basic Evaluation with Command Line

To evaluate a model using pre-generated outputs, run:

```bash
export OPENAI_API_KEY=<your_api_key>
alpaca_eval --model_outputs 'example/outputs.json'
```

This will:
1. Run evaluation on the outputs in the specified file
2. Create a leaderboard with your model's results
3. Save both the leaderboard and annotations in the same directory as your outputs file

Sources: [README.md:126-128](), [README.md:109-141]()

### Evaluating a Model by Generating Outputs

If you don't already have model outputs, you can evaluate a model directly:

```bash
alpaca_eval evaluate_from_model \
  --model_configs 'oasst_pythia_12b' \
  --annotators_config 'alpaca_eval_gpt4_turbo_fn'
```

This command:
1. Loads the AlpacaEval evaluation dataset
2. Generates outputs from the specified model
3. Evaluates those outputs against the reference model
4. Saves results in a results directory

Sources: [README.md:596-601](), [src/alpaca_eval/main.py:223-377]()

## Evaluation Workflow

```mermaid
flowchart TD
    subgraph "User Input"
        A["Model Outputs JSON"] -->|alpaca_eval| B["evaluate()"]
        C["Model Name/Config"] -->|alpaca_eval evaluate_from_model| D["evaluate_from_model()"]
    end
    
    subgraph "Evaluation Process"
        B --> E["PairwiseAnnotator"]
        D --> F["Generate Outputs"]
        F --> B
        
        E --> G["Annotate Comparisons"]
        G --> H["Calculate Metrics"]
    end
    
    subgraph "Output"
        H --> I["Leaderboard CSV"]
        H --> J["Annotations JSON"]
    end
```

Sources: [README.md:33-42](), [src/alpaca_eval/main.py:17-221](), [src/alpaca_eval/main.py:378-466]()

## Understanding the Input Format

AlpacaEval expects model outputs in a specific JSON format:

```json
[
  {
    "instruction": "What are the names of some famous actors that started their careers on Broadway?",
    "output": "Many famous actors got their start on Broadway, including: 1. Audra McDonald...",
    "generator": "Qwen1.5-72B-Chat"
  },
  ...
]
```

Key fields:
- `instruction`: The task/question given to the model
- `output`: The model's response
- `generator`: (Optional) Name of the model that produced the output

Sources: [README.md:132-141](), [results/Qwen1.5-72B-Chat/model_outputs.json:1-7]()

## Main Use Cases

### Evaluating a Model with Existing Outputs

If you already have model outputs in JSON format, use the `evaluate` command:

```bash
alpaca_eval --model_outputs 'path/to/outputs.json' \
  --annotators_config 'alpaca_eval_gpt4_turbo_fn' \
  --output_path 'results/my_model' \
  --name 'My Custom Model'
```

This example:
- Evaluates your model outputs against the default GPT-4 reference
- Uses the recommended GPT-4 Turbo function-calling evaluator
- Saves results to the specified output path
- Names your model in the leaderboard

Sources: [README.md:587-589](), [src/alpaca_eval/main.py:17-221]()

### Generating a Leaderboard with Multiple Models

To compare multiple models at once:

```bash
alpaca_eval make_leaderboard \
  --leaderboard_path 'path/to/save/leaderboard.csv' \
  --all_model_outputs 'path/to/all_outputs/*.json'
```

This creates a comprehensive leaderboard comparing all model outputs found in the specified directory.

Sources: [README.md:639-646](), [src/alpaca_eval/main.py:379-467]()

## Command Options and API Reference

The following table summarizes the main commands available in AlpacaEval:

| Command | Purpose | Key Parameters |
| ------- | ------- | -------------- |
| `evaluate` | Evaluate existing model outputs | `--model_outputs`, `--reference_outputs`, `--annotators_config` |
| `evaluate_from_model` | Generate and evaluate model outputs | `--model_configs`, `--reference_model_configs`, `--evaluation_dataset` |
| `make_leaderboard` | Create a leaderboard for multiple models | `--all_model_outputs`, `--leaderboard_path` |
| `analyze_evaluators` | Analyze evaluator quality | `--annotators_config` |

Sources: [README.md:148-172](), [src/alpaca_eval/main.py:17-221](), [src/alpaca_eval/main.py:223-377](), [src/alpaca_eval/main.py:379-467](), [src/alpaca_eval/main.py:469-568]()

### Example Command with All Options

```bash
alpaca_eval evaluate \
  --model_outputs 'example/outputs.json' \
  --reference_outputs 'path/to/reference.json' \
  --annotators_config 'weighted_alpaca_eval_gpt4_turbo' \
  --name 'My Model' \
  --output_path 'results/evaluation' \
  --precomputed_leaderboard 'path/to/leaderboard.csv' \
  --fn_metric 'get_length_controlled_winrate' \
  --sort_by 'length_controlled_winrate' \
  --max_instances 100
```

This command shows the full flexibility of the evaluation process, allowing you to specify custom reference outputs, metrics, and limit the evaluation to a subset of examples.

Sources: [src/alpaca_eval/main.py:17-221](), [README.md:132-141]()

## The Annotation Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "AlpacaEval CLI"
    participant Annotator as "PairwiseAnnotator"
    participant LLM as "LLM (e.g., GPT-4)"
    participant Metrics as "Metrics Module"
    
    User->>CLI: alpaca_eval --model_outputs 'outputs.json'
    CLI->>Annotator: Call annotate_head2head()
    Annotator->>Annotator: Prep data (dedupe, randomize)
    Annotator->>LLM: Request comparison via fn_completions
    LLM->>Annotator: Return annotations
    Annotator->>Annotator: Parse with fn_completion_parser
    Annotator->>CLI: Return annotations
    CLI->>Metrics: Call fn_metric (e.g., get_length_controlled_winrate)
    Metrics->>CLI: Return metrics
    CLI->>User: Display leaderboard
```

Sources: [src/alpaca_eval/annotators/pairwise_evaluator.py:155-193](), [src/alpaca_eval/main.py:155-181](), [src/alpaca_eval/main.py:214-221]()

## Advanced Usage Examples

### Python API Usage

You can also use AlpacaEval as a Python library:

```python
import alpaca_eval
import datasets

# Load evaluation dataset
eval_set = datasets.load_dataset("tatsu-lab/alpaca_eval", "alpaca_eval")["eval"]

# Prepare model outputs
outputs = []
for example in eval_set:
    # Generate outputs using your model
    output = your_model_generate(example["instruction"])
    outputs.append({
        "instruction": example["instruction"],
        "output": output,
        "generator": "my_model"
    })

# Run evaluation
df_leaderboard, annotations = alpaca_eval.evaluate(
    model_outputs=outputs,
    annotators_config='alpaca_eval_gpt4_turbo_fn',
    is_return_instead_of_print=True
)

# Access results
print(f"Win rate: {df_leaderboard.loc['my_model', 'win_rate']}")
print(f"Length-controlled win rate: {df_leaderboard.loc['my_model', 'length_controlled_winrate']}")
```

Sources: [README.md:562-569](), [src/alpaca_eval/main.py:17-221]()

### Customizing Evaluators

You can use different evaluators based on your requirements:

```bash
# Using GPT-4 with function calling
alpaca_eval --model_outputs 'outputs.json' --annotators_config 'alpaca_eval_gpt4_fn'

# Using Claude for evaluation
alpaca_eval --model_outputs 'outputs.json' --annotators_config 'claude'

# Using a budget-friendly evaluator
alpaca_eval --model_outputs 'outputs.json' --annotators_config 'chatgpt_fn'
```

Sources: [README.md:587-589](), [README.md:371-393]()

### Evaluator Architecture

```mermaid
classDiagram
    BaseAnnotator <|-- PairwiseAnnotatorLocal
    PairwiseAnnotatorLocal <|-- PairwiseAnnotator
    BaseAnnotatorJSON <|-- PairwiseAnnotator
    SingleAnnotator <|-- SinglePairwiseAnnotator
    
    class BaseAnnotator {
        +__call__(to_annotate, chunksize)
        +_preprocess(to_annotate)
        +_annotate(df_to_annotate)
        +_postprocess_and_store_(df_annotated, to_annotate)
    }
    
    class PairwiseAnnotatorLocal {
        +annotate_pairs(to_annotate)
        +annotate_samples(all_outputs)
        +annotate_head2head(outputs_1, outputs_2)
        +set_noise(p_label_flip)
    }
    
    class PairwiseAnnotator {
        +caching_path
        +save(path)
        +load_(path)
    }
    
    class SinglePairwiseAnnotator {
        +__call__(df_to_annotate)
        +is_randomize_output_order
    }
```

Sources: [src/alpaca_eval/annotators/pairwise_evaluator.py:38-312](), [src/alpaca_eval/annotators/pairwise_evaluator.py:323-324](), [src/alpaca_eval/annotators/pairwise_evaluator.py:327-363]()

## Tips and Best Practices

### Choosing the Right Evaluator

The table below compares different annotators to help you choose:

| Annotator | Human Agreement | Price per 1000 examples | Speed | Length Bias |
|-----------|-----------------|-------------------------|-------|-------------|
| weighted_alpaca_eval_gpt4_turbo | 68.6% | $6.3 | Fast | Medium |
| alpaca_eval_gpt4 | 69.2% | $13.6 | Medium | Medium |
| alpaca_eval_gpt4_turbo_fn | 68.1% | $5.5 | Fast | Medium |
| claude | 65.3% | $3.3 | Fast | Medium |
| chatgpt_fn | 57.3% | $0.8 | Fast | Low |

For most cases, we recommend `weighted_alpaca_eval_gpt4_turbo` for the best balance of accuracy and cost.

Sources: [README.md:276-283](), [README.md:371-393]()

### Interpreting Results

The main evaluation metrics are:

- **Win Rate**: The percentage of times your model's outputs are preferred over the reference model
- **Length-Controlled Win Rate**: Win rate adjusted to control for output length bias
- **Standard Error**: Uncertainty in the win rate estimation

A model with a length-controlled win rate > 50% is outperforming the reference model when controlling for length bias.

Sources: [README.md:192-205](), [README.md:219-220]()

### Caching and Performance Tips

- Annotations are cached by default to avoid recomputation
- Use `chunksize` to process large datasets in manageable batches
- Set `max_instances` for quick initial testing
- For cost-sensitive evaluations, use `chatgpt_fn` annotator
- When evaluating multiple models, use `make_leaderboard` for efficiency

Sources: [README.md:611-625](), [src/alpaca_eval/main.py:274-276](), [src/alpaca_eval/main.py:285-289]()

## Integration with Model Providers

AlpacaEval supports multiple model providers:

```mermaid
flowchart LR
    User["User Command"] --> CLI["alpaca_eval evaluate_from_model"]
    
    CLI --> ModelConfigs["Model Configs"]
    ModelConfigs --> |"model_name, prompt_template"| Decoders
    
    subgraph Decoders["get_fn_completions()"]
        OpenAI["openai_completions"]
        Anthropic["anthropic_completions"]
        HuggingFace["huggingface_completions"]
        VLLM["vllm_local_completions"]
        OtherAPIs["Other Provider APIs"]
    end
    
    Decoders --> Outputs["Model Outputs"]
    Outputs --> Evaluation["Evaluation Pipeline"]
```

Examples for different model providers:

```bash
# OpenAI model
alpaca_eval evaluate_from_model --model_configs 'gpt4'

# Anthropic model
alpaca_eval evaluate_from_model --model_configs 'claude'

# HuggingFace model (local)
alpaca_eval evaluate_from_model --model_configs 'falcon_7b'

# HuggingFace model (via API)
alpaca_eval evaluate_from_model --model_configs 'hf_falcon_7b'
```

Sources: [README.md:596-606](), [src/alpaca_eval/main.py:301-328](), [src/alpaca_eval/models_configs/Qwen1.5-72B-Chat/configs.yaml:1-16](), [src/alpaca_eval/models_configs/Snorkel-Mistral-PairRM-DPO/configs.yaml:1-12]()

## Conclusion

These examples demonstrate the core usage patterns of AlpacaEval. The system is designed to be flexible and allow for customization at every step of the evaluation process.

For more details about the underlying evaluation system, see the [Core Evaluation System](#2) page. For information about the leaderboard system, see the [Leaderboard System](#3) page.