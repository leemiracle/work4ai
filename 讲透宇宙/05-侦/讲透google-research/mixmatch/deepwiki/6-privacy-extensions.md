<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/mixmatch · page 6 Privacy Extensions · fetched 2026-11-24 -->

# Privacy Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/privacy/svhn_noisy_labels_gnmax_t200_ts_150_n_40_david_convention.json](data/privacy/svhn_noisy_labels_gnmax_t200_ts_150_n_40_david_convention.json)
- [data/privacy/svhn_noisy_labels_gnmax_t200_ts_200_n_40_david_convention.json](data/privacy/svhn_noisy_labels_gnmax_t200_ts_200_n_40_david_convention.json)
- [privacy/runs/mixmatch.sh](privacy/runs/mixmatch.sh)

</details>



## Purpose and Scope

This document covers the privacy-preserving extensions to the MixMatch semi-supervised learning framework. These extensions implement differential privacy mechanisms and noisy label experiments to enable privacy-preserving machine learning while maintaining model performance. 

For information about the core MixMatch algorithm, see [MixMatch](#4.1). For baseline supervised learning approaches, see [Fully Supervised Baselines](#5).

## Privacy-Preserving MixMatch Implementation

The privacy extensions center around the `pr_mixmatch.py` module, which adapts the standard MixMatch algorithm to incorporate differential privacy guarantees. The implementation leverages noisy labels and specialized training procedures to protect individual data privacy while maintaining semi-supervised learning effectiveness.

### Experimental Configuration

The privacy experiments are configured through standardized shell scripts that ensure reproducible results across multiple runs. Each experiment configuration specifies dataset parameters, privacy budgets, and model hyperparameters.

```mermaid
graph TB
    subgraph "Privacy Experiment Pipeline"
        A["privacy/runs/mixmatch.sh"] --> B["pr_mixmatch.py"]
        B --> C["SVHN Dataset"]
        B --> D["Noisy Labels"]
        B --> E["Privacy Budget"]
        
        C --> F["Training Loop"]
        D --> F
        E --> F
        
        F --> G["experiments/privacy/"]
        G --> H["Model Checkpoints"]
        G --> I["Privacy Metrics"]
        G --> J["Accuracy Results"]
    end
    
    K["svhn_noisy_labels_gnmax_*.json"] --> D
```

**Experiment Configuration Pipeline**

Sources: [privacy/runs/mixmatch.sh:17-19]()

### Hyperparameter Configuration

The privacy experiments use specific hyperparameters optimized for privacy-utility tradeoffs:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `dataset` | `svhn200.0@138-1` | SVHN with 200 labeled samples |
| `beta` | `0.75` | MixUp interpolation parameter |
| `w_match` | `75` | Consistency loss weight |
| `runs` | `0-9` | Multiple experimental runs |

Sources: [privacy/runs/mixmatch.sh:18]()

## Noisy Labels System

The privacy framework incorporates a sophisticated noisy labels mechanism that provides differential privacy guarantees while preserving training signal. The system uses Gaussian Noise Max (GNMAX) techniques to add calibrated noise to label assignments.

### Noisy Label Data Structure

The noisy labels are stored in JSON format with specific naming conventions that encode the privacy parameters:

```mermaid
graph LR
    subgraph "Noisy Label File Structure"
        A["svhn_noisy_labels_gnmax"] --> B["_t200"]
        B --> C["_ts_150"] 
        C --> D["_n_40"]
        D --> E["_david_convention.json"]
    end
    
    subgraph "Parameters"
        F["Temperature: 200"]
        G["Training Steps: 150"]
        H["Noise Parameter: 40"]
        I["Labeling Convention"]
    end
    
    B --> F
    C --> G
    D --> H
    E --> I
```

**Noisy Labels Parameter Encoding**

### Label Assignment Strategy

The noisy labels follow a specific assignment strategy where:
- Valid labels are integers 0-9 representing SVHN digit classes
- Unlabeled samples are marked with `-1`
- Label noise is applied according to differential privacy constraints

| Label Type | Value Range | Count | Purpose |
|------------|-------------|-------|---------|
| Digit Labels | `0-9` | ~2,400 | Noisy supervised signals |
| Unlabeled | `-1` | ~4,800 | Semi-supervised learning |

Sources: [data/privacy/svhn_noisy_labels_gnmax_t200_ts_150_n_40_david_convention.json:1-7500]()

## Privacy Mechanisms

The privacy extensions implement multiple privacy-preserving techniques that work together to provide formal differential privacy guarantees.

### GNMAX Privacy Mechanism

The Gaussian Noise Max mechanism adds calibrated Gaussian noise to the model outputs before selecting the maximum response. This provides differential privacy while maintaining utility for semi-supervised learning.

```mermaid
flowchart TD
    subgraph "GNMAX Privacy Flow"
        A["Model Predictions"] --> B["Add Gaussian Noise"]
        B --> C["Apply Temperature Scaling"]
        C --> D["Select Maximum Response"]
        D --> E["Generate Noisy Labels"]
        
        F["Privacy Budget ε"] --> B
        G["Temperature t=200"] --> C
        H["Noise Parameter n=40"] --> B
    end
    
    E --> I["Training with Noisy Labels"]
    I --> J["Updated Model"]
    J --> A
```

**GNMAX Privacy Mechanism Flow**

### Privacy Budget Management

The system manages privacy budgets across multiple training iterations to ensure cumulative privacy guarantees. The privacy accounting tracks:

- Per-iteration privacy expenditure
- Cumulative privacy loss
- Composition bounds for multiple mechanisms

Sources: [data/privacy/svhn_noisy_labels_gnmax_t200_ts_150_n_40_david_convention.json:1]()

## Integration with Core Framework

The privacy extensions integrate seamlessly with the core MixMatch framework while adding privacy-specific components.

```mermaid
graph TB
    subgraph "Core MixMatch"
        A["mixmatch.py"]
        B["libml/data.py"]
        C["libml/train.py"]
    end
    
    subgraph "Privacy Extensions"  
        D["privacy/pr_mixmatch.py"]
        E["privacy/runs/mixmatch.sh"]
        F["data/privacy/*.json"]
    end
    
    subgraph "Shared Components"
        G["libml/models.py"]
        H["libml/layers.py"] 
        I["libml/utils.py"]
    end
    
    D --> A
    D --> G
    D --> H
    D --> I
    E --> D
    F --> D
    
    A --> B
    A --> C
    B --> G
    C --> H
```

**Privacy Extensions Architecture Integration**

### Training Pipeline Modifications

The privacy-aware training pipeline modifies the standard MixMatch training loop to incorporate:

- Noisy label handling
- Privacy budget tracking  
- Differential privacy mechanisms
- Privacy metric computation

The training outputs include both standard accuracy metrics and privacy-specific measurements to evaluate the privacy-utility tradeoff.

Sources: [privacy/runs/mixmatch.sh:17-19](), [data/privacy/svhn_noisy_labels_gnmax_t200_ts_150_n_40_david_convention.json:1-50]()

---

