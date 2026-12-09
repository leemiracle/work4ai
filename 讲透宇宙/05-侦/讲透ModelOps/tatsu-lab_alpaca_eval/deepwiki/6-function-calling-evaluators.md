<!-- source: DeepWiki mcp.deepwiki.com · repo tatsu-lab/alpaca_eval · page 6 Function Calling Evaluators · fetched 2026-11-28 -->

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

