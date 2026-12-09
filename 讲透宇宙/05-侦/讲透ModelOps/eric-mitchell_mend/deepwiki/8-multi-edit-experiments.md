<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/mend · page 8 Multi-Edit Experiments · fetched 2026-11-28 -->

# Multi-Edit Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.yaml](config/config.yaml)

</details>



This document covers the configuration and execution of multi-edit experiments in MEND, where multiple model edits are applied within a single training or validation batch. Multi-edit experiments enable testing the system's ability to handle sequential edits and measure performance degradation (drawdown) across multiple modifications.

For information about single-edit workflows and basic algorithm usage, see [Getting Started](#2). For details about the underlying model editing algorithms, see [Model Editing Algorithms](#4).

## Batch Configuration for Multi-Edit Experiments

Multi-edit experiments require careful configuration of batch sizing parameters to properly allocate examples between edits and drawdown computation. The key parameters work together to define how many edits are performed per batch and how locality is measured.

### Core Configuration Parameters

The multi-edit system uses three primary configuration parameters:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `data.n_edits` | Number of edits to apply per batch | 5 |
| `batch_size` | Total training batch size | 6 |
| `val_batch_size` | Total validation batch size | 6 |

In this configuration, each batch contains `n_edits` examples for applying model edits, plus `batch_size - n_edits` examples for computing drawdown (locality evaluation).

```mermaid
graph TD
    A["Batch Configuration"] --> B["data.n_edits=5"]
    A --> C["batch_size=6"] 
    A --> D["val_batch_size=6"]
    
    B --> E["5 Edit Examples"]
    C --> F["1 Drawdown Example"]
    D --> G["1 Locality Example"]
    
    E --> H["Sequential Model Editing"]
    F --> I["Training Locality Loss"]
    G --> J["Validation Locality Metrics"]
    
    H --> K["Combined Training Objective"]
    I --> K
    
    J --> L["Multi-Edit Performance Evaluation"]
```

Sources: [README.md:45-52](), [config/config.yaml:49]()

## Training Batch Processing

During training, each batch is divided into edit examples and drawdown examples. The edit examples are processed sequentially to simulate multiple consecutive edits, while the drawdown examples measure how well the model retains performance on unrelated tasks.

### Sequential Edit Application

The training process applies edits in sequence within each batch:

```mermaid
graph LR
    A["Training Batch (size=6)"] --> B["Edit Examples (n=5)"]
    A --> C["Drawdown Example (n=1)"]
    
    B --> D["Edit 1"] --> E["Edit 2"] --> F["Edit 3"] --> G["Edit 4"] --> H["Edit 5"]
    
    D --> I["Model State 1"]
    E --> J["Model State 2"] 
    F --> K["Model State 3"]
    G --> L["Model State 4"]
    H --> M["Model State 5"]
    
    M --> N["Final Edited Model"]
    
    C --> O["Compute Locality Loss"]
    N --> O
    
    O --> P["Combined Training Loss"]
```

### Loss Computation

The training loss combines edit performance across all edits with locality preservation:

- **Edit Loss**: Computed across all `n_edits` examples in the batch
- **Locality Loss**: Computed on the remaining `batch_size - n_edits` examples using the final edited model state
- **Combined Loss**: Weighted combination controlled by `cedit` and `cloc` parameters

Sources: [README.md:45-52](), [config/config.yaml:16-18]()

## Validation Batch Processing

Validation follows a similar pattern but focuses on measuring performance rather than computing gradients for training. The validation process evaluates both edit effectiveness and locality preservation.

```mermaid
graph TD
    A["Validation Batch (val_batch_size=6)"] --> B["Edit Examples (n=5)"]
    A --> C["Locality Examples (n=1)"]
    
    B --> D["Sequential Edit Application"]
    D --> E["Edit Success Metrics"]
    
    C --> F["Locality Evaluation"]
    F --> G["Drawdown Metrics"]
    
    E --> H["Multi-Edit Performance Report"]
    G --> H
    
    H --> I["Edit Success Rate"]
    H --> J["Locality Preservation"]
    H --> K["Performance Degradation"]
```

### Validation Metrics

Multi-edit validation tracks several key metrics:

- **Edit Success Rate**: Percentage of successful edits across all `n_edits` in the batch
- **Locality Preservation**: Performance on unrelated examples after all edits are applied
- **Sequential Performance**: How edit success changes across the sequence of edits
- **Drawdown Measurement**: Quantified performance degradation on held-out tasks

Sources: [README.md:45-52](), [config/config.yaml:51-55]()

## Configuration Examples

### Small-Scale Multi-Edit

For testing with a small number of edits:

```bash
python -m run +alg=mend +experiment=gen +model=distilgpt2 \
    data.n_edits=3 batch_size=4 val_batch_size=4 \
    data.wiki_webtext=False
```

This configuration applies 3 edits per batch with 1 example reserved for drawdown computation.

### Large-Scale Multi-Edit

For more intensive multi-edit experiments:

```bash
python -m run +alg=mend +experiment=gen +model=gpt2 \
    data.n_edits=10 batch_size=12 val_batch_size=12 \
    accumulate_bs=24
```

This configuration processes 10 edits per batch with 2 examples for drawdown, using gradient accumulation for larger effective batch sizes.

### Algorithm-Specific Considerations

Different algorithms may require different batch size relationships:

| Algorithm | Recommended Pattern | Notes |
|-----------|-------------------|-------|
| `mend` | `batch_size = n_edits + 1` | Standard multi-edit pattern |
| `efk` | `batch_size = n_edits + 2` | Extra locality examples for OneShotLearner |
| `enn` | `batch_size = n_edits * 2` | Inner/outer loop considerations |
| `ft` | `batch_size = n_edits + 1` | Conservative editing with locality |

Sources: [README.md:28-44](), [config/config.yaml:13-14]()

## Advanced Multi-Edit Patterns

### Experiment-Specific Configuration

Different experiment types require different approaches to multi-edit configuration:

```mermaid
graph TB
    A["Multi-Edit Configuration"] --> B["Text Generation (gen)"]
    A --> C["Fact Checking (fc)"]
    A --> D["Question Answering (qa)"]
    
    B --> E["WikiText/OpenWebText Locality"]
    B --> F["GPT Model Compatibility"]
    
    C --> G["FEVER Dataset Locality"]
    C --> H["BERT Model Constraints"]
    
    D --> I["Natural Questions Locality"]
    D --> J["Seq2Seq Model Requirements"]
    
    E --> K["data.wiki_webtext=False"]
    G --> L["Standard Configuration"]
    I --> M["data.zsre_nq=False"]
```

### Memory and Performance Considerations

Multi-edit experiments increase memory usage and computation time:

- **Memory Scaling**: Memory usage scales roughly linearly with `n_edits`
- **Computation Time**: Sequential edit application increases training time
- **Gradient Accumulation**: Use `accumulate_bs` to manage memory with large `n_edits`
- **Validation Frequency**: Consider adjusting `val_interval` for longer multi-edit runs

Sources: [README.md:38-44](), [config/config.yaml:15](), [config/config.yaml:11]()

---

