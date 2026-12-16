<!-- source: DeepWiki mcp.deepwiki.com · repo open-thought/reasoning-gym · page 9 Integration and Usage · fetched 2026-12-07 -->

# Integration and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GALLERY.md](GALLERY.md)
- [eval/README.md](eval/README.md)
- [eval/eval.py](eval/eval.py)
- [eval/eval_config.py](eval/eval_config.py)
- [eval/generate_config.py](eval/generate_config.py)
- [examples/OpenRLHF/.gitignore](examples/OpenRLHF/.gitignore)
- [examples/OpenRLHF/custom_reward.py](examples/OpenRLHF/custom_reward.py)
- [examples/OpenRLHF/custom_reward_ppo.sh](examples/OpenRLHF/custom_reward_ppo.sh)
- [pyproject.toml](pyproject.toml)
- [reasoning_gym/__init__.py](reasoning_gym/__init__.py)
- [reasoning_gym/dataset.py](reasoning_gym/dataset.py)
- [reasoning_gym/utils.py](reasoning_gym/utils.py)
- [scripts/generate_gallery.py](scripts/generate_gallery.py)
- [tests/test_dataset.py](tests/test_dataset.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page provides comprehensive guidance on integrating and using the Reasoning Gym framework in various applications, evaluation tools, and training setups. For detailed information about creating custom datasets, see [Custom Dataset Creation](#9.1), and for specific training integrations, see [Training Integration](#9.2).

## Basic Integration

At its core, Reasoning Gym is designed to be easily integrated into any pipeline requiring procedural reasoning tasks. Here's a high-level overview of how the integration works:

```mermaid
flowchart TD
    subgraph "Basic Integration Flow"
        Import["1. Import Reasoning Gym"]
        Create["2. Create Dataset"]
        Access["3. Access Examples"]
        Score["4. Score Answers"]
    end
    
    Import --> Create
    Create --> Access
    Access --> Score
    
    subgraph "Advanced Integration" 
        Eval["Evaluation Framework"]
        Train["Training Integration"]
        Custom["Custom Datasets"]
    end
    
    Score --> Eval
    Score --> Train
    Create --> Custom
```

### Importing the Library

The first step is to import the library:

```python
import reasoning_gym
```

You can also import specific modules for particular task domains:

```python
from reasoning_gym import arithmetic, algorithmic, games, graphs
```

Sources: [reasoning_gym/__init__.py:1-25]()

### Creating and Using Datasets

Creating a dataset is done through the factory pattern:

```python
# Basic creation with default settings
dataset = reasoning_gym.create_dataset('chain_sum')

# With configuration parameters
dataset = reasoning_gym.create_dataset('chain_sum', 
                                      size=100, 
                                      seed=42, 
                                      min_terms=3, 
                                      max_terms=5)
```

Once created, you can access examples as a regular Python iterable:

```python
# Access a specific example
example = dataset[0]

# Iterate through examples
for example in dataset:
    question = example["question"]
    answer = example["answer"]
    metadata = example["metadata"]
    
    # Process the example...
```

Sources: [reasoning_gym/__init__.py:5-25](), [reasoning_gym/dataset.py:1-73]()

### Scoring Answers

A key feature of Reasoning Gym is the ability to score model-generated answers against ground truth:

```python
# Get an example
example = dataset[0]

# Get model response (from your LLM integration)
model_answer = "..."  # Your model's answer

# Score the answer (returns a float between 0.0 and 1.0)
score = dataset.score_answer(model_answer, example)
```

Sources: [reasoning_gym/dataset.py:63-72](), [reasoning_gym/utils.py:24-120]()

### Utility Functions

The framework provides useful utility functions for handling answers:

```python
from reasoning_gym.utils import extract_answer, format_number

# Extract answer from a completion with tags
completion = "I think the answer is <answer>42</answer>"
answer = extract_answer(completion)  # Returns "42"

# Format numbers consistently
formatted = format_number(3.14159, max_decimals=2)  # Returns "3.14"
```

Sources: [reasoning_gym/utils.py:24-38](), [reasoning_gym/utils.py:41-81]()

## Component Integration Architecture

The following diagram illustrates how the key components in Reasoning Gym connect and how they can be integrated with external systems:

```mermaid
classDiagram
    class Factory {
        +DATASETS: dict
        +register_dataset(name, dataset_cls, config_cls)
        +create_dataset(name, **kwargs)
        +get_score_answer_fn(name)
    }
    
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class ReseedingDataset {
        +dataset: ProceduralDataset
        +chunk_size: int
        +_create_chunk(chunk_num)
        +__next__()
    }
    
    class AsyncModelEvaluator {
        +config: EvalConfig
        +client: AsyncOpenAI
        +get_model_response(prompt)
        +process_entry(dataset, entry, index)
        +evaluate_dataset(category, config)
    }
    
    class CustomModelIntegration {
        +dataset: ProceduralDataset
        +evaluate()
        +train()
    }
    
    Factory --> ProceduralDataset: creates
    ProceduralDataset --> ReseedingDataset: wrapped by
    ProceduralDataset --> AsyncModelEvaluator: provides tasks
    ProceduralDataset --> CustomModelIntegration: provides tasks & rewards
```

Sources: [reasoning_gym/dataset.py:10-73](), [reasoning_gym/dataset.py:78-129](), [eval/eval.py:163-513]()

## Evaluation Framework Integration

The Reasoning Gym includes a powerful asynchronous evaluation framework for testing models on reasoning tasks.

### Evaluation Flow

```mermaid
flowchart LR
    subgraph "Evaluation Setup"
        Config["1. Configure\nEvaluation"]
        Dataset["2. Select\nDatasets"]
        Model["3. Configure\nModel API"]
    end
    
    subgraph "Evaluation Process"
        Submit["4. Submit\nTasks"]
        Process["5. Process\nResponses"]
        Score["6. Score\nAnswers"]
        Aggregate["7. Aggregate\nResults"]
    end
    
    Config --> Dataset
    Dataset --> Model
    Model --> Submit
    Submit --> Process
    Process --> Score
    Score --> Aggregate
```

### Using the Evaluation Framework

The evaluation framework can be used as follows:

```python
from eval.eval_config import EvalConfig
from eval.eval import AsyncModelEvaluator

# Load configuration from YAML
config = EvalConfig.from_yaml("config.yaml")

# Initialize evaluator
evaluator = AsyncModelEvaluator(
    config=config,
    api_key="your-api-key",
    base_url="https://openrouter.ai/api/v1",
    verbose=False
)

# Run evaluation
results = await evaluator.run_evaluation()
```

The YAML configuration structure:

```yaml
model: "meta-llama/llama-3-70b-instruct"
provider: "Anthropic"  # Optional
output_dir: "results"
max_concurrent: 10
default_size: 20  # Default size for all datasets
default_seed: 42  # Default seed for all datasets
system_prompt_id: "default"  # Use predefined prompt

categories:
  - category: "arithmetic"
    datasets:
      - dataset: "chain_sum"
        size: 50
        params:
          min_terms: 3
          max_terms: 5
```

Sources: [eval/eval.py:163-388](), [eval/eval_config.py:44-181](), [eval/README.md:1-199]()

### Handling Evaluation Results

The evaluation produces a structured output with detailed metrics:

```python
# Access results
for category in results["categories"]:
    category_name = category["name"]
    
    for dataset_result in category["datasets"]:
        dataset_name = dataset_result["name"]
        avg_score = dataset_result["average_best_score"]
        print(f"{category_name}/{dataset_name}: {avg_score:.2f}")
        
        # Access individual examples if needed
        for example in dataset_result["results"]:
            question = example["question"]
            expected = example["expected_answer"]
            model_answer = example["best_model_answer"]
            score = example["best_score"]
```

Sources: [eval/eval.py:258-286](), [eval/eval.py:474-487]()

## Data Flow Architecture

This diagram illustrates the data flow when using Reasoning Gym with models and evaluation systems:

```mermaid
flowchart TD
    Factory["reasoning_gym.create_dataset()"]
    Dataset["ProceduralDataset"]
    ModelAPI["LLM API Integration"]
    Evaluator["AsyncModelEvaluator"]
    Scoring["dataset.score_answer()"]
    Results["Evaluation Results"]
    
    Factory -->|"creates"| Dataset
    Dataset -->|"questions"| ModelAPI
    ModelAPI -->|"answers"| Scoring
    Dataset -->|"tasks"| Evaluator
    Evaluator -->|"batched requests"| ModelAPI
    ModelAPI -->|"batched responses"| Evaluator
    Evaluator -->|"score requests"| Scoring
    Scoring -->|"rewards"| Evaluator
    Evaluator -->|"aggregates"| Results
```

Sources: [reasoning_gym/dataset.py:10-73](), [eval/eval.py:163-513](), [reasoning_gym/utils.py:24-120]()

## Code-to-Concept Mapping

The following diagram maps natural language concepts to the actual code entities in Reasoning Gym:

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Tasks["Reasoning Tasks"]
        Questions["Questions"]
        Answers["Answers"]
        Rewards["Reward Signals"]
        Models["Language Models"]
    end
    
    subgraph "Code Entities"
        ProceduralDS["ProceduralDataset"]
        Factory["create_dataset()"]
        ScoreMethod["score_answer()"]
        AsyncEval["AsyncModelEvaluator"]
        Utils["extract_answer()"]
    end
    
    Tasks ---|"implemented as"| ProceduralDS
    Questions ---|"generated by"| Factory
    Answers ---|"evaluated by"| ScoreMethod
    Rewards ---|"computed by"| ScoreMethod
    Models ---|"integrated via"| AsyncEval
    Answers ---|"extracted by"| Utils
```

Sources: [reasoning_gym/dataset.py:10-73](), [reasoning_gym/__init__.py:5-25](), [eval/eval.py:163-513](), [reasoning_gym/utils.py:24-38]()

## Infinite Dataset Generation

For training scenarios requiring unlimited examples, you can use `ReseedingDataset` to create an infinite stream of examples:

```python
from reasoning_gym.dataset import ReseedingDataset

# Create base dataset
base_dataset = reasoning_gym.create_dataset('chain_sum', seed=42)

# Create infinite dataset with specified chunk size
infinite_dataset = ReseedingDataset(base_dataset, chunk_size=500)

# Use in training loop (will never run out of examples)
for i, example in enumerate(infinite_dataset):
    if i >= 10000:  # Can specify any limit
        break
        
    # Process example...
```

Sources: [reasoning_gym/dataset.py:78-129](), [tests/test_dataset.py:7-41]()

## Gallery Integration

The Reasoning Gym includes a gallery of dataset examples that can be useful for exploration and understanding:

```python
# View all available datasets with examples
from pathlib import Path
gallery_path = Path("GALLERY.md")
if gallery_path.exists():
    print(f"Gallery available at {gallery_path}")
else:
    # Generate the gallery
    from scripts.generate_gallery import generate_gallery
    gallery_content = generate_gallery()
    with open("GALLERY.md", "w") as f:
        f.write(gallery_content)
```

Sources: [scripts/generate_gallery.py:11-84](), [GALLERY.md:1-20]()

## OpenRLHF Training Integration

Reasoning Gym can be integrated with reinforcement learning frameworks like OpenRLHF:

```mermaid
flowchart TD
    Dataset["Reasoning Gym Dataset"] -->|"provides tasks"| ReasoningGymDataset["ReasoningGymDataset Wrapper"]
    ReasoningGymDataset -->|"provides examples"| ExperienceMaker["AlgorithmicRewardExperienceMaker"]
    ExperienceMaker -->|"compute rewards"| ScoreAnswer["dataset.score_answer()"]
    ExperienceMaker -->|"provides experiences"| PPOTrainer["PPOTrainer"]
    PPOTrainer -->|"trains"| Model["Language Model"]
```

The example in `examples/OpenRLHF/` demonstrates how to use Reasoning Gym for reinforcement learning with custom rewards:

```bash
# Example command to run training
./custom_reward_ppo.sh
```

Configuration parameters in the script include:
- `--prompt_data chain_sum`: The Reasoning Gym dataset to use
- `--input_key question`: The key for input prompts
- `--normalize_reward`: Normalize the rewards
- Other PPO-specific parameters

Sources: [examples/OpenRLHF/custom_reward_ppo.sh:1-35](), [examples/OpenRLHF/custom_reward.py:45-75](), [examples/OpenRLHF/custom_reward.py:82-148]()

## Conclusion

The Reasoning Gym framework provides flexible integration options for a variety of use cases:

1. **Simple Dataset Usage**: Create datasets, access examples, and score answers
2. **Evaluation Integration**: Comprehensive evaluation of models using the AsyncModelEvaluator
3. **Training Integration**: Integration with reinforcement learning frameworks using custom rewards
4. **Custom Integration**: Build custom integrations using the ProceduralDataset interface

For more details about creating custom datasets, see [Custom Dataset Creation](#9.1), and for specific training integrations, see [Training Integration](#9.2).

Sources: [reasoning_gym/__init__.py:1-25](), [reasoning_gym/dataset.py:1-130](), [eval/eval.py:1-513](), [examples/OpenRLHF/custom_reward.py:1-647]()

---

