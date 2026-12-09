<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/wanda · page 3 Model Evaluation · fetched 2026-11-28 -->

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/data.py](lib/data.py)
- [lib/eval.py](lib/eval.py)
- [main.py](main.py)

</details>



This document details the evaluation methodologies implemented in the Wanda repository for assessing the performance of pruned large language models (LLMs). The evaluation framework consists of two main components: perplexity measurement on the WikiText-2 dataset and zero-shot task evaluation across multiple benchmarks. For information about pruning methods, see [Pruning Methods](#2.1).

## Evaluation Overview

The Wanda repository implements a comprehensive evaluation pipeline to measure how well pruned models maintain performance compared to their dense counterparts. This is critical for determining the effectiveness of different pruning approaches at various sparsity levels.

```mermaid
flowchart TD
    A["Pruned Model"] --> B["Evaluation Pipeline"]
    B --> C["Perplexity Evaluation"]
    B --> D["Zero-Shot Task Evaluation"]
    
    C --> C1["WikiText-2 Dataset"]
    C --> C2["Compute PPL Metric"]
    
    D --> D1["Task Suite"]
    D --> D2["Compute Task-Specific Metrics"]
    
    D1 --> T1["BoolQ"]
    D1 --> T2["RTE"]
    D1 --> T3["HellaSwag"]
    D1 --> T4["WinoGrande"]
    D1 --> T5["ARC-Easy"]
    D1 --> T6["ARC-Challenge"]
    D1 --> T7["OpenBookQA"]
```

Sources: [main.py:82-103](), [lib/eval.py:13-29](), [lib/eval.py:132-164]()

## Perplexity Evaluation

Perplexity (PPL) is the primary metric used to evaluate language model quality after pruning. Lower perplexity indicates better model performance. The evaluation process uses the WikiText-2 dataset, a collection of good and featured articles from Wikipedia.

### Implementation Details

The perplexity evaluation is implemented in two main functions:

1. `eval_ppl`: The main entry point for perplexity evaluation
2. `eval_ppl_wikitext`: Core function that calculates perplexity on WikiText-2 test data

```mermaid
sequenceDiagram
    participant M as "main.py"
    participant E as "eval.py:eval_ppl()"
    participant W as "eval.py:eval_ppl_wikitext()"
    participant D as "data.py:get_loaders()"
    
    M->>E: Call with model and tokenizer
    E->>D: Load WikiText-2 dataset
    D-->>E: Return test loader
    E->>W: Forward test data
    W->>W: Calculate NLL losses
    W->>W: Compute perplexity
    W-->>E: Return perplexity value
    E-->>M: Return test perplexity
    M->>M: Log results
```

Sources: [lib/eval.py:14-29](), [lib/eval.py:83-129](), [lib/data.py:19-38]()

### Perplexity Calculation Process

The perplexity evaluation follows this process:

1. Load the WikiText-2 test dataset
2. Tokenize the text using the model's tokenizer
3. Process the tokens in sequence length chunks
4. Feed each chunk through the model to generate logits
5. Calculate cross-entropy loss between predicted and actual next tokens
6. Compute perplexity as exp(average loss)

```
PPL = exp(Σ(NLL) / (nsamples * seqlen))
```

where NLL is the negative log-likelihood loss, nsamples is the number of samples, and seqlen is the sequence length.

Sources: [lib/eval.py:83-129]()

## Zero-Shot Task Evaluation

To comprehensively evaluate model capabilities beyond perplexity, the repository implements zero-shot evaluation across multiple NLP tasks. This provides a broader assessment of how pruning affects model performance on diverse reasoning tasks.

### Supported Tasks

| Task Name | Description | Metric |
|-----------|-------------|--------|
| BoolQ | Boolean question answering | Accuracy |
| RTE | Recognizing textual entailment | Accuracy |
| HellaSwag | Commonsense reasoning | Accuracy |
| WinoGrande | Commonsense reasoning | Accuracy |
| ARC-Easy | Easy grade-school science questions | Accuracy |
| ARC-Challenge | Challenging grade-school science questions | Accuracy |
| OpenBookQA | Open-book question answering | Accuracy |

Sources: [main.py:98](), [lib/eval.py:132-164]()

### Implementation

The zero-shot evaluation is implemented using the `lm_eval` library, which provides a standardized interface for evaluating language models on a variety of tasks. The primary function is `eval_zero_shot`, which takes the following arguments:

- `model_name`: Identifier of the model
- `model`: The actual model object
- `tokenizer`: Tokenizer for the model
- `task_list`: List of tasks to evaluate
- `num_fewshot`: Number of examples to provide (0 for zero-shot)
- `use_accelerate`: Whether to use Hugging Face's Accelerate library

```mermaid
flowchart TD
    A["eval_zero_shot()"] --> B["Pattern Match Task Names"]
    B --> C["Prepare Model Arguments"]
    C --> D["Call evaluator.simple_evaluate()"]
    D --> E["Return Results Dictionary"]
    
    subgraph "Task Evaluation"
        F["Process Each Task"]
        G["Generate Predictions"]
        H["Calculate Metrics"]
    end
    
    D --> F
    F --> G
    G --> H
    H --> E
```

Sources: [lib/eval.py:132-164]()

## Using the Evaluation Framework

The evaluation framework is integrated into the main pruning pipeline and can be used with the following command-line arguments:

### Perplexity Evaluation

Perplexity evaluation is performed automatically after pruning. The results are printed to the console and saved to a log file.

Example output:
```
wikitext perplexity 10.7843
```

### Zero-Shot Evaluation

Zero-shot evaluation is optional and can be enabled using the `--eval_zero_shot` flag:

```bash
python main.py --model llama-7b --sparsity_ratio 0.5 --prune_method wanda --eval_zero_shot
```

For very large models (30B, 65B, 70B parameters), the `accelerate` flag is automatically set to distribute the model across multiple GPUs.

Sources: [main.py:93-103]()

## Evaluation Results Interpretation

The evaluation results can be interpreted as follows:

1. **Perplexity**: Lower is better. The baseline (unpruned) model's perplexity can be obtained by running with `--sparsity_ratio 0`.

2. **Zero-shot tasks**: Higher accuracy is better. Results are reported as a dictionary with task names as keys and performance metrics as values.

Example result structure:
```
{
  "results": {
    "boolq": {"acc": 0.7654},
    "rte": {"acc": 0.6821},
    "hellaswag": {"acc": 0.5432},
    "winogrande": {"acc": 0.6789},
    "arc_easy": {"acc": 0.7123},
    "arc_challenge": {"acc": 0.4567},
    "openbookqa": {"acc": 0.5678}
  }
}
```

The combination of perplexity and zero-shot task evaluation provides a comprehensive assessment of how well a pruned model maintains its language modeling and reasoning capabilities compared to the original dense model.

Sources: [main.py:82-103](), [lib/eval.py:132-164]()

---

