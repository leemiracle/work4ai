<!-- source: DeepWiki mcp.deepwiki.com · repo tatsu-lab/alpaca_eval · page 5 Configuration System · fetched 2026-11-28 -->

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

