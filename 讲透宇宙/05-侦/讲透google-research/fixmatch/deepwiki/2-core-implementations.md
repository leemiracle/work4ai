<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/fixmatch · page 2 Core Implementations · fetched 2026-11-24 -->

# Core Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fixmatch.py](fixmatch.py)
- [uda.py](uda.py)

</details>



This document provides an overview of the main semi-supervised learning implementations in the FixMatch repository. It describes the key algorithms, their implementation details, and how they interact with each other. For specific details about individual algorithms, see [FixMatch Algorithm](#2.1) and [UDA Algorithm](#2.2). For information about how data is managed, see [Data Management](#2.3).

## Overview of Core Implementations

The FixMatch repository contains implementations of two primary semi-supervised learning algorithms:

1. **FixMatch** - A consistency regularization method that combines weak and strong augmentations with pseudo-labeling
2. **UDA (Unsupervised Data Augmentation)** - A method that uses KL divergence and temperature sharpening with confidence-based masking

Both implementations share a common framework built on TensorFlow and follow similar patterns for training, model definition, and evaluation.

```mermaid
graph TD
    subgraph "Core Implementations"
        direction LR
        fixmatch["FixMatch Class<br>(fixmatch.py)"]
        uda["UDA Class<br>(uda.py)"]
        ctaremixmatch["CTAReMixMatch<br>(Base Class)"]
        multimodel["MultiModel<br>(Base Class)"]
    end

    subgraph "Key Features"
        direction TB
        pslabels["Pseudo-Labeling"]
        consistency["Consistency Regularization"]
        augmentation["Augmentation Strategies"]
        kld["KL Divergence"]
        tsa["Training Signal Annealing"]
        conf["Confidence Thresholding"]
    end

    multimodel --> ctaremixmatch
    ctaremixmatch --> fixmatch
    multimodel --> uda

    fixmatch --> pslabels
    fixmatch --> consistency
    fixmatch --> augmentation
    fixmatch --> conf

    uda --> kld
    uda --> tsa
    uda --> augmentation
    uda --> conf
```

Sources: [fixmatch.py:44-47](). [uda.py:33-34]()

## Implementation Relationships

Both FixMatch and UDA extend base classes that provide common functionality. FixMatch extends `CTAReMixMatch`, which itself extends the `MultiModel` class. UDA extends `MultiModel` directly. This inheritance structure provides a common framework while allowing for algorithm-specific implementations.

```mermaid
classDiagram
    class MultiModel {
        +train()
        +model()
        +gen_labeled_fn()
        +gen_unlabeled_fn()
        +classifier()
    }
    class CTAReMixMatch {
        +AUGMENT_POOL_CLASS
        +train()
        +model()
    }
    class FixMatch {
        +AUGMENT_POOL_CLASS: AugmentPoolCTACutOut
        +train()
        +model()
    }
    class UDA {
        +TSA_MODES
        +tsa_threshold()
        +tsa_loss_mask()
        +confidence_based_masking()
        +softmax_temperature_controlling()
        +kl_divergence_from_logits()
        +entropy_from_logits()
        +train()
        +model()
    }
    
    MultiModel <|-- CTAReMixMatch
    CTAReMixMatch <|-- FixMatch
    MultiModel <|-- UDA
```

Sources: [fixmatch.py:44-46](). [uda.py:33-34]()

## FixMatch Core Implementation

The FixMatch algorithm uses the following key components:

1. **Augmentation Strategy**: Uses weak and strong augmentations for unlabeled data
2. **Pseudo-Labeling**: Generates pseudo-labels from weakly augmented unlabeled examples
3. **Confidence Thresholding**: Applies a confidence mask to filter unreliable pseudo-labels
4. **Consistency Loss**: Forces model predictions to be consistent between weak and strong augmentations

### FixMatch Algorithm Flow

```mermaid
flowchart TD
    subgraph "FixMatch Data Processing"
        labeled["Labeled Data"]
        unlabeled["Unlabeled Data"]
        weak["Weak Augmentation"]
        strong["Strong Augmentation"]
        
        unlabeled --> weak --> weakAug["Weakly Augmented<br>Unlabeled Data"]
        unlabeled --> strong --> strongAug["Strongly Augmented<br>Unlabeled Data"]
    end
    
    subgraph "FixMatch Loss Computation"
        logits_x["Logits (Labeled)"]
        logits_weak["Logits (Weak Aug)"]
        logits_strong["Logits (Strong Aug)"]
        
        weakAug --> logits_weak
        strongAug --> logits_strong
        labeled --> logits_x
        
        logits_weak --> pseudoLabel["Pseudo-Labels<br>(from Weak Aug)"]
        pseudoLabel --> confMask["Confidence Mask<br>(threshold ≥ 0.95)"]
        
        logits_x --> loss_xe["Supervised Loss<br>(Cross-Entropy)"]
        
        logits_strong --> loss_xeu["Unsupervised Loss<br>(Cross-Entropy)"]
        confMask --> loss_xeu
        
        loss_xe --> totalLoss["Total Loss"]
        loss_xeu --> totalLoss
    end
    
    totalLoss --> optimizer["MomentumOptimizer<br>(Nesterov)"]
    optimizer --> train["Model Update"]
```

Sources: [fixmatch.py:47-83](), [fixmatch.py:85-138]()

### Key FixMatch Components

1. **AugmentPoolCTACutOut**: Custom augmentation class that applies CTAugment with CutOut for strong augmentation
   ```python
   class AugmentPoolCTACutOut(augment.AugmentPoolCTA):
       # Custom augmentation implementation
   ```

2. **Model Function**: Defines the computational graph for training and evaluation
   - Takes labeled and unlabeled data as input
   - Computes logits for both weak and strong augmentations
   - Applies confidence thresholding for pseudo-labels
   - Combines supervised and unsupervised losses

3. **Train Method**: Implements the training loop
   - Creates data iterators for labeled and unlabeled data
   - Uses MonitoredTrainingSession for checkpointing
   - Calls training steps within a progress loop

Sources: [fixmatch.py:29-41](), [fixmatch.py:85-138](), [fixmatch.py:47-83]()

## UDA Core Implementation

UDA (Unsupervised Data Augmentation) implementation provides an alternative approach to semi-supervised learning with several unique features:

1. **Training Signal Annealing (TSA)**: Gradually releases the supervised signal during training
2. **Temperature Controlling**: Sharpens probability distributions for pseudo-labels
3. **KL Divergence**: Uses KL divergence instead of cross-entropy for consistency loss
4. **Entropy Minimization**: Optional entropy minimization term in the loss function

### UDA Algorithm Flow

```mermaid
flowchart TD
    subgraph "UDA Data Processing"
        labeled["Labeled Data"]
        unlabeled["Unlabeled Data"]
        weak["Weak Augmentation"]
        strong["Strong Augmentation"]
        
        unlabeled --> weak --> weakAug["Weakly Augmented<br>Unlabeled Data"]
        unlabeled --> strong --> strongAug["Strongly Augmented<br>Unlabeled Data"]
    end
    
    subgraph "UDA Loss Computation"
        logits_x["Logits (Labeled)"]
        logits_weak["Logits (Weak Aug)"]
        logits_strong["Logits (Strong Aug)"]
        
        weakAug --> logits_weak
        strongAug --> logits_strong
        labeled --> logits_x
        
        logits_weak --> tempControl["Temperature<br>Controlling"]
        tempControl --> pseudoLabel["Pseudo-Labels"]
        pseudoLabel --> confMask["Confidence Mask<br>(threshold ≥ 0.95)"]
        
        logits_x --> tsa["TSA Mask"]
        tsa --> loss_xe["Supervised Loss<br>(masked)"]
        
        logits_weak --> entropy["Entropy Loss"]
        
        logits_strong --> kld["KL Divergence"]
        confMask --> kld
        
        loss_xe --> totalLoss["Total Loss"]
        kld --> totalLoss
        entropy --> totalLoss
    end
    
    totalLoss --> optimizer["MomentumOptimizer<br>(Nesterov)"]
    optimizer --> train["Model Update"]
```

Sources: [uda.py:90-126](), [uda.py:128-192]()

### Key UDA Components

1. **TSA Methods**: Implements different TSA (Training Signal Annealing) strategies
   ```python
   TSA_MODES = 'no exp linear log'.split()
   
   def tsa_threshold(self, tsa, scale=5, tsa_pos=10, **kwargs):
       # Computes threshold based on training progress
   ```

2. **Loss Functions**: Implements specialized loss functions
   ```python
   def kl_divergence_from_logits(p_logits, q_logits):
       # KL divergence between two distributions
   
   def entropy_from_logits(logits):
       # Entropy of a distribution
   ```

3. **Confidence Masking**: Filters predictions based on confidence
   ```python
   def confidence_based_masking(logits, p_class=None, thresh=0.9):
       # Creates mask for high-confidence predictions
   ```

4. **Temperature Control**: Sharpens probability distributions
   ```python
   def softmax_temperature_controlling(logits, T):
       # Controls the "peakiness" of distributions
   ```

Sources: [uda.py:34-89](), [uda.py:128-192]()

## Common Implementation Patterns

Both FixMatch and UDA share several implementation patterns:

### Shared Training Loop Structure

Both implementations use a similar training loop structure:
1. Create data iterators for labeled and unlabeled data
2. Set up a MonitoredTrainingSession for checkpointing
3. Run training steps within a progress loop with tqdm
4. Report evaluation metrics periodically

```mermaid
flowchart LR
    subgraph "Common Training Loop"
        setupData["Setup Data Iterators"]
        setupSession["Setup Training Session"]
        loop["Training Loop"]
        eval["Periodic Evaluation"]
        
        setupData --> setupSession --> loop
        loop --> eval
        eval --> loop
    end
```

Sources: [fixmatch.py:47-83](), [uda.py:90-126]()

### Model Structure

Both implementations define a model function that:
1. Takes placeholders for labeled and unlabeled data
2. Computes logits using a shared classifier
3. Interleaves data processing to improve batch normalization
4. Computes losses for supervised and unsupervised components
5. Sets up an optimizer with exponential moving average (EMA)

### Config Parameters

The implementations share similar configuration parameters with some algorithm-specific additions:

| Parameter | Description | FixMatch | UDA |
|-----------|-------------|----------|-----|
| `wu` | Weight for unsupervised loss | ✓ | ✓ |
| `wd` | Weight decay | ✓ | ✓ |
| `confidence` | Threshold for pseudo-label confidence | ✓ | ✓ |
| `uratio` | Ratio of unlabeled to labeled batch size | ✓ | ✓ |
| `temperature` | Softmax sharpening temperature | ✗ | ✓ |
| `tsa` | Training signal annealing mode | ✗ | ✓ |
| `we` | Entropy minimization weight | ✗ | ✓ |

Sources: [fixmatch.py:163-176](), [uda.py:223-239]()

## Usage and Extension

Both core implementations can be used directly or extended for custom semi-supervised learning approaches. The repository contains several ablation studies ([Ablation Studies](#3)) that extend these core implementations to analyze the impact of different components.

To customize these implementations, users can:
1. Extend the `FixMatch` or `UDA` classes
2. Override the `model` method to modify the loss computation
3. Override the `train` method to change the training loop
4. Modify the augmentation strategies by providing custom augmentation classes

Sources: [fixmatch.py:141-160](), [uda.py:195-218]()

---

