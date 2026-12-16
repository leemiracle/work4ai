<!-- source: DeepWiki mcp.deepwiki.com · repo open-thought/reasoning-gym · page 8 Evaluation Framework · fetched 2026-12-07 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/eval.py](eval/eval.py)
- [eval/eval_config.py](eval/eval_config.py)
- [eval/generate_config.py](eval/generate_config.py)
- [examples/OpenRLHF/.gitignore](examples/OpenRLHF/.gitignore)
- [examples/OpenRLHF/custom_reward.py](examples/OpenRLHF/custom_reward.py)
- [examples/OpenRLHF/custom_reward_ppo.sh](examples/OpenRLHF/custom_reward_ppo.sh)
- [reasoning_gym/dataset.py](reasoning_gym/dataset.py)
- [reasoning_gym/utils.py](reasoning_gym/utils.py)
- [tests/test_dataset.py](tests/test_dataset.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The Evaluation Framework is a robust, asynchronous system for evaluating language model performance on reasoning tasks from the Reasoning Gym. It provides standardized methods to measure model accuracy across diverse reasoning tasks, supports concurrent API calls, and includes features for resuming evaluations and aggregating results. This document details the architecture, components, and usage of the evaluation framework.

For information about the Curriculum Learning system that controls task difficulty, see [Curriculum Learning](#7).

## Architecture Overview

The evaluation framework is designed to efficiently test language models on reasoning tasks via API-based integrations. It organizes datasets into categories, handles concurrent evaluation, and provides comprehensive scoring and result analysis.

```mermaid
flowchart TB
    subgraph "Evaluation Framework"
        direction TB
        EvalConfig["EvalConfig\nConfiguration"]
        AsyncEval["AsyncModelEvaluator\nEvaluation Controller"]
        CheckpointMgr["CheckpointManager\nResumable Evaluation"]
        Utils["Utility Functions\nAnswer Extraction & Scoring"]
        
        EvalConfig --> AsyncEval
        AsyncEval --> CheckpointMgr
        AsyncEval --> Utils
        
        subgraph "Evaluation Process"
            Dataset["ProceduralDataset"]
            OpenRouter["OpenRouter API"]
            Results["Evaluation Results"]
            Summary["Result Summary"]
            
            Dataset --> AsyncEval
            AsyncEval --> OpenRouter
            OpenRouter --> AsyncEval
            AsyncEval --> Results
            Results --> Summary
        end
    end
    
    subgraph "External Components"
        ReasoningGym["Reasoning Gym Datasets"]
        APIKey["OpenRouter API Key"]
        ModelProviders["Model Providers\n(e.g., Anthropic, OpenAI)"]
    end
    
    ReasoningGym --> Dataset
    APIKey --> OpenRouter
    ModelProviders --> OpenRouter
```

Sources: [eval/eval.py:1-925](), [eval/README.md:1-200]()

## Key Components

### AsyncModelEvaluator

The `AsyncModelEvaluator` is the central component responsible for coordinating the evaluation process. It handles API calls, processes responses, and calculates evaluation metrics.

```mermaid
classDiagram
    class AsyncModelEvaluator {
        +config: EvalConfig
        +client: AsyncOpenAI
        +semaphore: Semaphore
        +checkpoint_manager: CheckpointManager
        +get_model_response(prompt)
        +process_entry(dataset, entry, index, name)
        +evaluate_dataset(category, config)
        +evaluate_category(config)
        +evaluate_all()
        +generate_summary(results)
        +save_results(results)
    }
    
    class CheckpointManager {
        +output_dir: Path
        +completed_datasets: set
        +previous_category_results: dict
        +load_checkpoint()
        +is_dataset_completed(category, dataset)
        +mark_dataset_completed(category, dataset)
        +get_dataset_result(category, dataset)
    }
    
    AsyncModelEvaluator --> CheckpointManager: uses
```

Sources: [eval/eval.py:163-774]()

### Configuration Classes

The evaluation framework uses a hierarchical configuration system that defines how datasets and evaluation parameters are organized.

```mermaid
classDiagram
    class EvalConfig {
        +model: str
        +provider: str
        +system_prompt: str
        +output_dir: str
        +max_concurrent: int
        +categories: list[CategoryConfig]
        +get_system_prompt()
        +from_yaml(yaml_path)
        +from_json(json_path)
    }
    
    class CategoryConfig {
        +category: str
        +datasets: list[DatasetConfig]
    }
    
    class DatasetConfig {
        +dataset: str
        +size: int
        +seed: int
        +params: dict
    }
    
    EvalConfig *-- CategoryConfig: contains
    CategoryConfig *-- DatasetConfig: contains
```

Sources: [eval/eval_config.py:1-182]()

## Evaluation Workflow

The evaluation process follows a sequence of operations from configuration to result aggregation:

```mermaid
sequenceDiagram
    participant User
    participant EvalPy as "eval.py"
    participant Config as "EvalConfig"
    participant Evaluator as "AsyncModelEvaluator"
    participant Datasets as "Reasoning Gym Datasets"
    participant API as "OpenRouter API"
    participant Results as "Results Processing"
    
    User->>EvalPy: Run eval.py with config
    EvalPy->>Config: Load config (YAML/JSON)
    Config->>Evaluator: Initialize evaluator
    
    loop For each category
        loop For each dataset
            Evaluator->>Datasets: Create dataset instance
            
            loop For each example
                Evaluator->>Evaluator: Generate prompt
                Evaluator->>API: Send API request
                API-->>Evaluator: Return model response
                Evaluator->>Evaluator: Extract answer
                Evaluator->>Datasets: Score answer
                Evaluator->>Results: Record result
            end
            
            Evaluator->>Results: Calculate dataset metrics
            Evaluator->>Results: Save dataset results
        end
        Evaluator->>Results: Update partial summary
    end
    
    Evaluator->>Results: Generate final summary
    Results-->>User: Display evaluation summary
```

Sources: [eval/eval.py:383-686]()

## Configuration

The evaluation framework uses YAML or JSON configuration files to specify which datasets to evaluate, model parameters, and evaluation settings.

### Basic Configuration Structure

```yaml
model: "anthropic/claude-3.5-sonnet"
provider: "Anthropic"
output_dir: "results"
max_concurrent: 5
default_size: 50
default_seed: 45
system_prompt_id: "default"  # or "direct", "simple", etc.

categories:
  - category: "algorithmic"
    datasets:
      - dataset: "count_primes"
      - dataset: "game_of_life"
      
  - category: "arithmetic"
    datasets:
      - dataset: "chain_sum"
        size: 20
        seed: 123
        params:
          min_digits: 2
          allow_negation: true
```

You can specify system prompts using predefined IDs or custom text:

| System Prompt ID | Purpose |
|------------------|---------|
| "default" | Step-by-step reasoning with answer tags |
| "direct" | Direct answer only with answer tags |
| "simple" | Concise reasoning with answer tags |
| "DeepSeekZero" | Specialized format for DeepSeek models |
| "chain_of_draft" | Minimal draft thinking steps |

Sources: [eval/README.md:46-113](), [reasoning_gym/utils.py:7-21]()

## Running Evaluations

The evaluation script provides several command-line options for customizing evaluation runs:

```
python eval.py --config config.yaml [options]
```

Key options include:

| Option | Description |
|--------|-------------|
| `--model MODEL` | Override model specified in config |
| `--output-dir DIR` | Override output directory |
| `--category CATEGORY` | Evaluate only datasets from this category |
| `--max-concurrent NUM` | Maximum number of concurrent API calls |
| `--n NUM` | Number of completions per prompt |
| `--base-url URL` | API base URL (default: OpenRouter) |
| `--save-metadata` | Save entry metadata in results |
| `--full-results` | Save the full results file |
| `--verbose` | Print detailed model responses |
| `--resume DIR` | Resume evaluation from specified directory |

Sources: [eval/eval.py:7-25]()

### Generating Configurations

The framework includes a utility script for generating configuration files:

```
python generate_config.py --output my_config.yaml --model "anthropic/claude-3.5-sonnet" --category algorithmic
```

This generates a configuration file with all registered datasets from the specified category.

Sources: [eval/generate_config.py:1-133]()

## Result Processing and Output

The evaluation framework produces structured output directories with detailed results:

```mermaid
flowchart LR
    subgraph "Results Directory Structure"
        direction TB
        ResultsDir["results/"]
        ModelDir["model_name_timestamp/"]
        SummaryFile["summary.json"]
        ResultsFile["results.json"]
        
        subgraph CategoryDirs["Category Directories"]
            AlgoDir["algorithmic/"]
            ArithDir["arithmetic/"]
            GraphDir["graphs/"]
        end
        
        subgraph DatasetResults["Dataset Result Files"]
            AlgoFiles["dataset1.json\ndataset2.json"]
            ArithFiles["dataset3.json\ndataset4.json"]
        end
        
        ResultsDir --> ModelDir
        ModelDir --> SummaryFile
        ModelDir --> ResultsFile
        ModelDir --> CategoryDirs
        AlgoDir --> AlgoFiles
        ArithDir --> ArithFiles
    end
```

### Result Metrics

For each dataset entry, the framework calculates:

- **Best score**: Highest score among multiple completions (if `--n > 1`)
- **Mean score**: Average score across all completions
- **Success rate**: Percentage of correct answers (score = 1.0)

The summary also includes aggregate metrics across datasets and categories.

Sources: [eval/eval.py:569-586](), [eval/eval.py:688-729]()

## Resumable Evaluations

The framework includes a robust checkpointing system that allows interrupted evaluations to be resumed:

```mermaid
sequenceDiagram
    participant User
    participant Eval as "eval.py"
    participant CheckpointMgr as "CheckpointManager"
    participant FileSystem as "File System"
    
    User->>Eval: Run evaluation
    
    loop For each dataset
        Eval->>CheckpointMgr: is_dataset_completed?
        CheckpointMgr-->>Eval: check result
        
        alt Dataset not completed
            Eval->>Eval: Evaluate dataset
            Eval->>CheckpointMgr: mark_dataset_completed
            CheckpointMgr->>FileSystem: Save checkpoint
            Eval->>FileSystem: Save dataset results
        else Dataset already completed
            Eval->>CheckpointMgr: get_dataset_result
            CheckpointMgr-->>FileSystem: Load previous results
            FileSystem-->>Eval: Return loaded results
        end
    end
    
    User->>Eval: Interrupt evaluation
    
    Note over User,FileSystem: Later...
    
    User->>Eval: Resume with --resume flag
    Eval->>CheckpointMgr: load_checkpoint
    CheckpointMgr->>FileSystem: Read checkpoint file
    FileSystem-->>CheckpointMgr: Return completed datasets
    
    Note over Eval,FileSystem: Continue from where it left off
```

Sources: [eval/eval.py:46-141](), [eval/eval.py:515-539]()

## Integration with Training Frameworks

The evaluation framework can be integrated with training frameworks like OpenRLHF for reinforcement learning from model feedback.

```mermaid
flowchart LR
    subgraph "Training Workflow"
        ReasoningGym["Reasoning Gym Datasets"]
        Evaluator["Evaluation Framework"]
        OpenRLHF["OpenRLHF"]
        Optimizer["PPO Optimizer"]
        
        ReasoningGym --> |"Task Definitions"| OpenRLHF
        Evaluator --> |"Reward Function"| OpenRLHF
        OpenRLHF --> |"Experience"| Optimizer
        Optimizer --> |"Model Updates"| OpenRLHF
    end
```

The `examples/OpenRLHF` directory contains integration examples that use the Reasoning Gym dataset for fine-tuning models with reinforcement learning.

Sources: [examples/OpenRLHF/custom_reward.py:82-497](), [examples/OpenRLHF/custom_reward_ppo.sh:1-35]()

## Answer Extraction and Scoring

The framework includes utility functions for extracting and scoring model answers:

```mermaid
flowchart LR
    subgraph "Answer Processing"
        ModelResponse["Model Response"]
        ExtractAnswer["extract_answer()"]
        ScoreAnswer["score_answer()"]
        Reward["Reward Score\n(0.0 to 1.0)"]
        
        ModelResponse --> ExtractAnswer
        ExtractAnswer --> |"Extracted Answer"| ScoreAnswer
        ScoreAnswer --> Reward
    end
```

The `extract_answer` function uses regular expressions to extract answers from tagged model responses:

```python
def extract_answer(completion: str, tag_name: str = "answer", strip: bool = True) -> Optional[str]:
    regex = f"<{tag_name}>\\s?(.*?)\\s?</{tag_name}>"
    matches = list(re.finditer(regex, completion, flags=re.DOTALL))
    if not matches:
        return None
    answer = matches[-1].group(1)
    if strip:
        answer = answer.strip()
    return answer
```

Each dataset implements a `score_answer` method that measures the correctness of model answers, returning a score between 0.0 and 1.0.

Sources: [reasoning_gym/utils.py:24-38](), [reasoning_gym/dataset.py:63-72]()

## Summary

The Evaluation Framework provides a comprehensive system for evaluating language model performance on reasoning tasks. Key features include:

1. **Asynchronous evaluation**: Efficiently tests models using concurrent API calls
2. **Configurable datasets**: Supports customized dataset parameters and sampling
3. **Resumable evaluation**: Handles interruptions with checkpoint management
4. **Structured results**: Produces detailed metrics and summary statistics
5. **Integration support**: Works with training frameworks like OpenRLHF

By following the configuration and usage guidelines in this document, you can effectively evaluate and compare model performance across diverse reasoning tasks.

---

