<!-- source: DeepWiki mcp.deepwiki.com · repo tatsu-lab/alpaca_eval · page 8 Examples & Usage · fetched 2026-11-28 -->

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