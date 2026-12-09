<!-- source: DeepWiki mcp.deepwiki.com · repo tatsu-lab/alpaca_eval · page 2 Core Evaluation System · fetched 2026-11-28 -->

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

