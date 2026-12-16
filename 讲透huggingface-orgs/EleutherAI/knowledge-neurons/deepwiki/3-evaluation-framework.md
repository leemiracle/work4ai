<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/knowledge-neurons · page 3 Evaluation Framework · fetched 2026-11-18 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pararel_evaluate.py](pararel_evaluate.py)
- [plot_pararel_results.py](plot_pararel_results.py)

</details>



The Evaluation Framework provides a systematic approach for validating the effectiveness of knowledge neuron identification and manipulation in transformer models. It uses the PARAREL dataset to assess whether identified neurons truly encode specific factual knowledge and how different manipulation methods affect model behavior. For details on the PARAREL dataset itself, see [PARAREL Dataset](#3.1).

## Overall Architecture

The evaluation framework operates through a multi-step process that tests both knowledge neuron identification and manipulation techniques:

```mermaid
flowchart TD
    subgraph "Data Processing"
        PD["pararel_expanded()"] --> PARAREL["PARAREL Dataset"]
        PARAREL --> DP["Distributed Processing"]
    end
    
    subgraph "Neuron Identification"
        DP --> KN["KnowledgeNeurons.get_refined_neurons()"]
        KN --> RN["Refined Neurons"]
    end
    
    subgraph "Knowledge Manipulation"
        RN --> SK["suppress_knowledge()"]
        RN --> EK["enhance_knowledge()"]
        SK --> SR["Suppression Results"]
        EK --> ER["Enhancement Results"]
    end
    
    subgraph "Evaluation"
        SR --> MC1["Measure Change in:
        - Probability
        - Correctness"]
        ER --> MC2["Measure Change in:
        - Probability
        - Correctness"]
        MC1 --> RC["Results Collection"]
        MC2 --> RC
    end
    
    subgraph "Visualization"
        RC --> RJ["Results JSON Files"]
        RJ --> PR["plot_pararel_results.py"]
        PR --> VP["Visualization Plots"]
    end
```

Sources: [pararel_evaluate.py:18-222](), [plot_pararel_results.py:1-105]()

## Distributed Evaluation Process

The evaluation framework leverages PyTorch's distributed processing capabilities to efficiently process the PARAREL dataset across multiple GPUs:

```mermaid
sequenceDiagram
    participant PE as pararel_evaluate.py
    participant KN as KnowledgeNeurons
    participant Data as PARAREL Dataset
    participant Viz as plot_pararel_results.py
    
    PE->>Data: Load data using pararel_expanded()
    PE->>PE: Split dataset by GPU rank
    
    loop For each GPU process
        PE->>KN: Initialize model and tokenizer
        
        loop For each UUID in assigned subset
            PE->>Data: Get prompts for UUID
            PE->>KN: get_refined_neurons(prompts, ground_truth)
            KN-->>PE: Return refined neurons
            
            PE->>Data: Get unrelated fact
            
            loop For each prompt of related fact
                PE->>KN: suppress_knowledge(prompt, gt, neurons)
                KN-->>PE: Return suppression results
                PE->>PE: Calculate probability change
                
                PE->>KN: enhance_knowledge(prompt, gt, neurons)
                KN-->>PE: Return enhancement results
                PE->>PE: Calculate probability change
            end
            
            loop For each prompt of unrelated fact
                PE->>KN: suppress_knowledge(prompt, unrelated_gt, neurons)
                KN-->>PE: Return suppression results
                PE->>PE: Calculate probability change
                
                PE->>KN: enhance_knowledge(prompt, unrelated_gt, neurons)
                KN-->>PE: Return enhancement results
                PE->>PE: Calculate probability change
            end
            
            PE->>PE: Store results for this UUID
        end
        
        PE->>PE: Save results to rank-specific JSON files
    end
    
    Viz->>PE: Load results from all JSON files
    Viz->>Viz: Format data for visualization
    Viz->>Viz: Generate plots for suppression/enhancement
```

Sources: [pararel_evaluate.py:64-70](), [pararel_evaluate.py:109-222]()

## Implementation Details

### Data Distribution Across GPUs

The PARAREL dataset is distributed across available GPUs using PyTorch's distributed processing system:

```python
NUM_REPLICAS = torch.cuda.device_count()
INDICES = list(range(len(PARAREL)))
INDICES = INDICES[args.local_rank : len(PARAREL) : NUM_REPLICAS]
```

Each GPU processes a subset of the PARAREL dataset, ensuring efficient parallel evaluation.

Sources: [pararel_evaluate.py:64-70]()

### Neuron Identification

For each fact in the PARAREL dataset, knowledge neurons are identified using the `get_refined_neurons` method:

```python
neurons = kn.get_refined_neurons(
    prompts=PROMPTS,
    ground_truth=GROUND_TRUTH.lower(),
    p=args.p,
    batch_size=args.batch_size,
    steps=args.steps,
    coarse_adaptive_threshold=args.adaptive_threshold,
    quiet=True,
)
```

The method takes several parameters:
- `p`: Threshold for neuron sharing percentage (default: 0.3)
- `steps`: Number of steps for integrated gradient calculation (default: 20)
- `coarse_adaptive_threshold`: Threshold for coarse neuron selection (default: 0.3)

Sources: [pararel_evaluate.py:88-96]()

### Knowledge Manipulation

The framework evaluates two manipulation methods:

1. **Suppression**: Zeroing out neuron activations to test if recall decreases
   ```python
   suppression_results, _ = kn.suppress_knowledge(PROMPT, gt, neurons, quiet=True)
   ```

2. **Enhancement**: Amplifying neuron activations to test if recall improves
   ```python
   enhancement_results, _ = kn.enhance_knowledge(PROMPT, gt, neurons, quiet=True)
   ```

These methods are applied to both related and unrelated facts to measure specificity.

Sources: [pararel_evaluate.py:153-155](), [pararel_evaluate.py:184-188]()

### Evaluation Metrics

The framework uses several metrics to evaluate the effectiveness of neuron identification and manipulation:

#### Probability Change

The percentage change in probability of the ground truth answer after manipulation:

```python
suppression_prob_diff = (suppression_results["after"]["gt_prob"] - suppression_results["before"]["gt_prob"]) / suppression_results["before"]["gt_prob"]
```

Sources: [pararel_evaluate.py:157-158](), [pararel_evaluate.py:160-161](), [pararel_evaluate.py:192-195]()

#### Answer Correctness

Whether the model's prediction (argmax completion) matches the ground truth:

```python
results_this_uuid["suppression"]["related"]["correct_before"].append(
    suppression_results["before"]["argmax_completion"] == gt
)
results_this_uuid["suppression"]["related"]["correct_after"].append(
    suppression_results["after"]["argmax_completion"] == gt
)
```

Sources: [pararel_evaluate.py:164-169](), [pararel_evaluate.py:171-176](), [pararel_evaluate.py:198-210]()

#### Related vs. Unrelated Comparison

The framework compares the effect of manipulating neurons on:
- Facts they were identified for (related)
- Facts they were not identified for (unrelated)

This comparison helps assess the specificity of the identified neurons.

Sources: [pararel_evaluate.py:150-176](), [pararel_evaluate.py:179-210]()

## Results Structure

The evaluation results are stored in a structured JSON format:

```mermaid
graph TD
    subgraph "Results JSON Structure"
        Results["Results"] --> UUID1["UUID 1"]
        Results --> UUID2["UUID 2"]
        Results --> UUIDn["UUID n"]
        
        UUID1 --> Supp["suppression"]
        UUID1 --> Enh["enhancement"]
        UUID1 --> Meta["Metadata:
        - n_refined_neurons
        - n_unrelated_neurons
        - relation_name"]
        
        Supp --> RelS["related"]
        Supp --> UnrelS["unrelated"]
        
        Enh --> RelE["related"]
        Enh --> UnrelE["unrelated"]
        
        RelS --> MetsS["Metrics:
        - pct_change[]
        - correct_before[]
        - correct_after[]
        - n_prompts"]
        
        UnrelS --> MetuS["Metrics:
        - pct_change[]
        - correct_before[]
        - correct_after[]
        - n_prompts"]
        
        RelE --> MetsE["Metrics:
        - pct_change[]
        - correct_before[]
        - correct_after[]
        - n_prompts"]
        
        UnrelE --> MetuE["Metrics:
        - pct_change[]
        - correct_before[]
        - correct_after[]
        - n_prompts"]
    end
```

Sources: [pararel_evaluate.py:121-148](), [pararel_evaluate.py:212-216]()

## Results Visualization

The `plot_pararel_results.py` script provides visualization capabilities for the evaluation results:

```mermaid
flowchart TD
    subgraph "plot_pararel_results.py"
        RJ["Results JSON Files"] --> Load["Load and Merge Results"]
        Load --> FD["format_data() Function"]
        FD --> Supp["Suppression Data"]
        FD --> Enh["Enhancement Data"]
        
        Supp --> PD1["plot_data() Function"]
        Enh --> PD2["plot_data() Function"]
        
        PD1 --> SP["Suppression Plot"]
        PD2 --> EP["Enhancement Plot"]
    end
    
    subgraph "Data Format"
        PF["pandas_format:
        - relation_name
        - pct_change
        - related"]
    end
    
    FD --> PF
```

The visualization shows:
1. Effect of suppressing neurons on related vs. unrelated facts
2. Effect of enhancing neurons on related vs. unrelated facts
3. Comparison across different relation types

Sources: [plot_pararel_results.py:12-65](), [plot_pararel_results.py:67-84](), [plot_pararel_results.py:86-105]()

## Command-Line Interface

The evaluation framework is configured through command-line arguments:

| Argument | Description | Default | File Reference |
|----------|-------------|---------|---------------|
| `--local_rank` | Local rank for multi-GPU processing | - | [pararel_evaluate.py:24-26]() |
| `--model_name` | Name of the language model to use | `"bert-base-uncased"` | [pararel_evaluate.py:27-32]() |
| `--results_dir` | Directory to save results | `"bert_base_uncased_neurons"` | [pararel_evaluate.py:33]() |
| `--batch_size` | Batch size for processing | 20 | [pararel_evaluate.py:34]() |
| `--steps` | Number of steps for integrated gradient calculation | 20 | [pararel_evaluate.py:35-40]() |
| `--adaptive_threshold` | Threshold for coarse neuron selection | 0.3 | [pararel_evaluate.py:41-46]() |
| `--p` | Threshold for neuron sharing percentage | 0.3 | [pararel_evaluate.py:47-52]() |
| `--seed` | Random seed | 42 | [pararel_evaluate.py:53]() |

Sources: [pararel_evaluate.py:20-53]()

## Usage Example

To run the evaluation on a multi-GPU system:

```bash
python -m torch.distributed.launch --nproc_per_node=NUM_GPUS_YOU_HAVE pararel_evaluate.py --model_name bert-base-uncased --results_dir my_results
```

To visualize the results:

```bash
python plot_pararel_results.py --results_dir my_results
```

The first line appears in a comment at the beginning of the evaluation script.

Sources: [pararel_evaluate.py:1](), [plot_pararel_results.py:88-89]()

---

