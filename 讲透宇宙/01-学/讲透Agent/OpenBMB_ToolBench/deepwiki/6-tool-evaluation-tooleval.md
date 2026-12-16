<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ToolBench · page 6 Tool Evaluation (ToolEval) · fetched 2026-11-13 -->

# Tool Evaluation (ToolEval)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/.DS_Store](assets/.DS_Store)
- [assets/instructiongeneration.png](assets/instructiongeneration.png)
- [assets/performance.png](assets/performance.png)
- [docs/index.html](docs/index.html)
- [toolbench/tooleval/README.md](toolbench/tooleval/README.md)
- [toolbench/tooleval/README_ZH.md](toolbench/tooleval/README_ZH.md)
- [toolbench/tooleval/evaluators/registered_cls/utils.py](toolbench/tooleval/evaluators/registered_cls/utils.py)

</details>



ToolEval is an automatic evaluation framework for assessing language models with tool-using capabilities. Inspired by AlpacaEval, ToolEval provides standardized metrics to measure how effectively models can use tools to solve tasks. This document covers the design, implementation, and usage of the ToolEval framework within the ToolBench ecosystem.

For information on the inference pipeline that generates the predictions to be evaluated, see [Inference Pipeline](#5) and its sub-pages.

## Overview

ToolEval addresses the challenge of evaluating tool-using language models by providing:

1. **Standardized Metrics**: Objective measurements to compare different models and approaches
2. **Automated Evaluation**: Reduces the need for time-consuming human evaluation
3. **Reproducible Results**: Consistent methodology for fair comparison

The framework has been validated to show high agreement with human evaluators - 87.1% agreement on pass rate and 80.3% agreement on win rate evaluation.

```mermaid
flowchart TB
    subgraph "ToolEval Framework"
        direction TB
        eval["Evaluation Process"]
        metrics["Evaluation Metrics"]
        results["Results & Leaderboard"]
        
        eval --> metrics --> results
    end
    
    subgraph "Evaluation Metrics"
        direction TB
        pass["Pass Rate Evaluation"]
        pref["Preference Evaluation"]
        
        pass --> pref
    end
    
    ModelPredictions[("Model Predictions\n(Action Sequences)")] --> eval
    results --> Leaderboard["ToolBench Leaderboard"]
```

Sources: [toolbench/tooleval/README.md:5-10](). [docs/index.html:97-103]()

## Evaluation Metrics

ToolEval implements two key evaluation metrics to assess model performance:

### Pass Rate

Pass rate measures the proportion of instructions successfully completed within a limited number of OpenAI API calls. This metric indicates the model's basic capability to understand instructions and execute the appropriate tool calls.

The evaluation process:
1. Takes a set of predictions from a model for test instructions
2. Uses an automatic evaluator (powered by ChatGPT) to determine if each prediction successfully completes the instruction
3. Calculates the percentage of successfully completed instructions

### Preference (Win Rate)

Preference evaluation compares pairs of answers from different models on the same instruction. The evaluator determines which answer is better based on predefined criteria. The win rate is the percentage of comparisons where a model's answer is preferred over a baseline model.

The evaluation process:
1. Takes prediction pairs from two models (candidate and reference)
2. Submits both to the evaluator multiple times
3. Calculates the win rate as the percentage of times the candidate model is preferred

```mermaid
flowchart LR
    subgraph "Pass Rate Evaluation"
        direction TB
        model_pred["Model Predictions"] --> pass_eval["Pass Rate Evaluator"]
        pass_eval --> pass_result["Pass Rate Result"]
    end
    
    subgraph "Preference Evaluation"
        direction TB
        candidate["Candidate Model Predictions"] --> pref_eval["Preference Evaluator"]
        reference["Reference Model Predictions"] --> pref_eval
        pref_eval --> win_rate["Win Rate Result"]
    end
    
    pass_result --> Leaderboard["Leaderboard Visualization"]
    win_rate --> Leaderboard
```

Sources: [toolbench/tooleval/README.md:5-10](). [docs/index.html:97-103]()

## Evaluation Process and Usage

The evaluation process involves preparing model predictions, running the evaluation scripts, and analyzing the results.

### Installation

To use ToolEval, first install the required packages:

```bash
pip install -r requirements.txt
```

### Data Preparation

Before evaluation, model predictions must be organized in a specific structure and preprocessed:

1. Create a directory with your model and method name (e.g., `chatgpt_cot`)
2. Inside this directory, create subdirectories for each test subset (G1_instruction, G1_tool, etc.)
3. Place the model predictions in these subdirectories
4. Preprocess the predictions using the conversion script

```mermaid
flowchart TD
    subgraph "Data Preparation Pipeline"
        direction TB
        raw["Raw Model Predictions"] --> organize["Organize Directory Structure"]
        organize --> convert["Convert to Standard Format"]
        convert --> eval_ready["Evaluation-Ready Data"]
    end
    
    subgraph "Directory Structure"
        direction TB
        model_dir["Model Directory (e.g., chatgpt_cot)"]
        test_sets["Test Subset Directories\n(G1_instruction, G1_tool, etc.)"]
        prediction_files["Prediction Files (.json)"]
        
        model_dir --> test_sets --> prediction_files
    end
    
    eval_ready --> PassRate["Pass Rate Evaluation"]
    eval_ready --> Preference["Preference Evaluation"]
```

Sources: [toolbench/tooleval/README.md:19-52]()

### Running Evaluations

#### Pass Rate Evaluation

To evaluate the pass rate of a model:

```bash
python eval_pass_rate.py \
    --converted_answer_path ${CONVERTED_ANSWER_PATH} \
    --save_path ${SAVE_PATH} \
    --reference_model ${CANDIDATE_MODEL} \
    --test_ids ../../data/test_ids/ \
    --max_eval_threads 20 \
    --evaluate_times 4
```

#### Preference Evaluation

To evaluate the preference between two models:

```bash
python eval_preference.py \
    --converted_answer_path ${CONVERTED_ANSWER_PATH} \
    --reference_model ${REFERENCE_MODEL} \
    --output_model ${CANDIDATE_MODEL} \
    --test_ids ../../data/test_ids/ \
    --save_path ${SAVE_PATH} \
    --pass_rate_result_path ${PASS_TARE_PATH} \
    --max_eval_threads 20 \
    --use_pass_rate true \
    --evaluate_times 4
```

Sources: [toolbench/tooleval/README.md:68-105]()

## Evaluation Data Formats

### Input Format for Evaluation

ToolEval requires model predictions to be converted into a standardized format for evaluation. The expected JSON format includes:

```json
[
    {
        "method": "method name",
        "total_steps": int, // integer count of total steps in answer details
        "final_answer": "final answer from the method",
        "answer_details": [{
            "role": "node role, can be system, user, assistant and tool",
            "message": "message for the node",
            "next": [// next steps, can have multiple elements if the node has multiple candidates
                {
                    "role": "",
                    "message": "",
                    "next": [...]
                },
                ... // more candidates
            ]
        }]
    },
    ... // more answers for the given query in the test data
]
```

This format captures the entire interaction sequence, including all steps taken by the model when using tools to solve a task.

Sources: [toolbench/tooleval/README.md:111-131]()

## OpenAI Key Configuration

ToolEval uses OpenAI's API for evaluation. The API keys should be stored in a JSON file:

```json
[
    {
        "username": "your_user_name",
        "passwd": "your_password",
        "api_key": "your_openai_key",
        "organization": "your_organization"
    },
    ...
]
```

The API key file can be specified either through the `API_POOL_FILE` environment variable or as a command-line argument.

Sources: [toolbench/tooleval/README.md:55-66](). [toolbench/tooleval/evaluators/registered_cls/utils.py:29-60]()

## ToolEval Architecture

The following diagram illustrates the core components of the ToolEval framework and their interactions:

```mermaid
classDiagram
    class PassRateEvaluator {
        +evaluate_pass_rate()
        -fn_completions()
    }
    
    class PreferenceEvaluator {
        +evaluate_preference()
        -fn_completions()
    }
    
    class BaseEvaluator {
        +fn_completions()
    }
    
    class OpenAINormalizedEvaluator {
        +fn_completions()
    }
    
    class OpenaiPoolRequest {
        +pool: List[Dict]
        +request()
        +__call__()
    }
    
    BaseEvaluator <|-- OpenAINormalizedEvaluator
    OpenAINormalizedEvaluator <-- PassRateEvaluator
    OpenAINormalizedEvaluator <-- PreferenceEvaluator
    OpenaiPoolRequest <-- OpenAINormalizedEvaluator
    
    PassRateEvaluator --> "eval_pass_rate.py"
    PreferenceEvaluator --> "eval_preference.py"
```

The core components include:

- **BaseEvaluator**: Abstract base class for all evaluators
- **OpenAINormalizedEvaluator**: Implements evaluation using OpenAI models
- **PassRateEvaluator**: Specific evaluator for pass rate metric
- **PreferenceEvaluator**: Specific evaluator for preference/win rate metric
- **OpenaiPoolRequest**: Manages API key rotation and requests to OpenAI API

Sources: [toolbench/tooleval/README.md:140-147](). [toolbench/tooleval/evaluators/registered_cls/utils.py:10-60]()

## ToolEval in the ToolBench Ecosystem

ToolEval is a key component of the ToolBench framework, serving as the evaluation mechanism for model performance. Here's how it fits into the broader ecosystem:

```mermaid
flowchart TD
    subgraph "ToolBench Framework"
        DataCollection["Data Collection"] --> ToolLLM["ToolLLM/ToolLLaMA"]
        ToolLLM --> InferencePipeline["Inference Pipeline"]
        InferencePipeline --> ModelPredictions["Model Predictions"]
        ModelPredictions --> ToolEval["ToolEval"]
        ToolEval --> Leaderboard["Leaderboard Visualization"]
    end
    
    subgraph "ToolEval Components"
        PassRateEval["Pass Rate\n(eval_pass_rate.py)"]
        PrefEval["Preference Evaluation\n(eval_preference.py)"]
        Evaluators["Evaluator Classes\n(registered_cls/)"]
        
        PassRateEval --> Results["Evaluation Results"]
        PrefEval --> Results
        Evaluators --> PassRateEval
        Evaluators --> PrefEval
    end
    
    ModelPredictions --> PassRateEval
    ModelPredictions --> PrefEval
    Results --> Leaderboard
```

Sources: [toolbench/tooleval/README.md:5-10](). [docs/index.html:97-108]()

## Custom Evaluator Creation

ToolEval allows for the creation of custom evaluators to adapt the evaluation process to specific needs.

### Steps to Create a New Evaluator

1. Create a config folder under `toolbench/tooleval/evaluators` named after your evaluator
2. Add a `config.yaml` file and an optional `template.txt` file to the folder
3. Create an evaluator class implementing the `fn_completions` function
4. Register the class using the `@register_evaluator` decorator

### Example Evaluator Class

Here is a simplified example of creating a custom evaluator:

```python
from evaluators import register_evaluator, BaseEvaluator
from typing import Dict, List

@register_evaluator
class MyEvaluator(BaseEvaluator):
    def __init__(self, config):
        super().__init__(
            fn_completions=self.fn_completions,
        )
        # Set your configuration here
    
    def fn_completions(self, query: Dict, answers: List[Dict]) -> int:
        # Implement your evaluator logic here
        # Return the index of the preferred answer
        return 0
```

Test the performance of custom evaluators using the `evaluators_comparison.py` script.

Sources: [toolbench/tooleval/README.md:142-171]()

## Leaderboard

The ToolEval framework includes a leaderboard visualization to display evaluation results. The leaderboard presents:

1. Win rates of methods compared to a baseline (typically ChatGPT-ReACT)
2. Performance on individual test subsets
3. Pass rates of different models and methods

The leaderboard is hosted on the [ToolBench website](https://openbmb.github.io/ToolBench/).

To update the leaderboard with results from a new model, submit the converted answer files to the ToolBench team or open a pull request.

```mermaid
flowchart LR
    subgraph "Leaderboard Components"
        WinRate["Win Rate Comparison"]
        SubsetPerformance["Subset Performance Radar Chart"]
        PassRateDisplay["Pass Rate Results"]
    end
    
    EvaluationResults["Evaluation Results\n(.csv format)"] --> WinRate
    EvaluationResults --> SubsetPerformance
    EvaluationResults --> PassRateDisplay
    
    WinRate --> WebDisplay["Web Visualization\n(index.html)"]
    SubsetPerformance --> WebDisplay
    PassRateDisplay --> WebDisplay
```

Sources: [toolbench/tooleval/README.md:135-137](). [docs/index.html:74-92]()

## Reliability of ToolEval

To validate the reliability of the ToolEval evaluator, the ToolBench team conducted a study comparing the automatic evaluator's judgments with human evaluations:

1. Sampled solution pairs from four different methods for 300 test instructions
2. Engaged human annotators to evaluate the pass rate and win rate
3. Found high agreement between the ChatGPT evaluator and human annotators:
   - 87.1% agreement on pass rate
   - 80.3% agreement on win rate

This high agreement demonstrates that the ToolEval framework provides reliable automatic evaluation that closely simulates human judgment.

Sources: [toolbench/tooleval/README.md:9-10](). [docs/index.html:106-107]()

## Limitations

While ToolEval provides a robust framework for evaluating tool-using models, it has some limitations:

1. It relies on language models (primarily ChatGPT) as evaluators, which may have their own biases
2. The evaluation focuses specifically on tool utilization capability, not all aspects of model performance
3. The framework is optimized for the RapidAPI tools used in ToolBench but may require adaptation for other tool ecosystems

Understanding these limitations is important when interpreting the results from ToolEval.

Sources: [docs/index.html:116-122]()

---

