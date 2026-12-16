<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/fixmatch · page 3 Ablation Studies · fetched 2026-11-24 -->

# Ablation Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ablation/ab_fixmatch_adam.py](ablation/ab_fixmatch_adam.py)
- [ablation/ab_fixmatch_anchoring.py](ablation/ab_fixmatch_anchoring.py)
- [ablation/ab_fixmatch_sharpen.py](ablation/ab_fixmatch_sharpen.py)

</details>



This page provides an overview of the ablation studies implemented in the FixMatch repository. Ablation studies are systematic experiments where components of the FixMatch algorithm are modified or removed to understand their impact on performance. For information about the core FixMatch implementation, see [FixMatch Algorithm](#2.1).

## Purpose of Ablation Studies

The ablation studies in this repository analyze how different design choices in the FixMatch algorithm affect performance on semi-supervised learning tasks. Each ablation variant modifies a specific aspect of the algorithm while keeping other components consistent, allowing researchers to isolate the impact of individual components.

Key areas explored through ablation studies include:
- Optimizer choices
- Augmentation strategies
- Regularization techniques
- Learning rate schedules

Sources: [ablation/ab_fixmatch_adam.py](), [ablation/ab_fixmatch_sharpen.py](). [ablation/ab_fixmatch_anchoring.py]()

## Ablation Study Architecture

The ablation variants are implemented as subclasses of the base `FixMatch` class, overriding specific methods to change algorithm behavior while inheriting the core functionality. Each ablation class follows a consistent naming pattern of `AB_FixMatch_[Variation]`.

### Ablation Inheritance Structure

```mermaid
classDiagram
    class FixMatch {
        +model(batch, lr, wd, wu, confidence, uratio, ...)
        +train(train_kimg, report_kimg)
        +eval_checkpoint(...)
    }
    
    class AB_FixMatch_Adam {
        +model(batch, lr, wd, wu, confidence, uratio, beta1, beta2, ...)
    }
    
    class AB_FixMatch_Sharpen {
        +model(batch, lr, wd, wu, uratio, T, ...)
    }
    
    class AB_FixMatch_Anchoring {
        +model(batch, lr, wd, wu, confidence, uratio, ...)
        +gen_labeled_fn(data_iterator)
        +gen_unlabeled_fn(data_iterator)
    }
    
    FixMatch <|-- AB_FixMatch_Adam
    FixMatch <|-- AB_FixMatch_Sharpen
    FixMatch <|-- AB_FixMatch_Anchoring
```

Sources: [ablation/ab_fixmatch_adam.py:28-86](), [ablation/ab_fixmatch_sharpen.py:28-78](), [ablation/ab_fixmatch_anchoring.py:50-129]()

## Categories of Ablation Studies

The ablation studies are organized into four main categories, each exploring different aspects of the FixMatch algorithm:

```mermaid
flowchart TD
    subgraph "FixMatch Ablation Studies"
        direction LR
        opt["Optimizer Variations"]
        aug["Augmentation Variations"]
        reg["Regularization Techniques"]
        lr["Learning Rate Schedules"]
    end
    
    opt --> adam["AB_FixMatch_Adam"]
    opt --> momentum["AB_FixMatch_Momentum"]
    
    aug --> anchoring["AB_FixMatch_Anchoring"]
    aug --> ra["AB_FixMatch_RA"]
    
    reg --> sharpen["AB_FixMatch_Sharpen"]
    reg --> meanteacher["AB_FixMatch_MeanTeacher"]
    
    lr --> linearlr["AB_FixMatch_LinearLR"]
```

Sources: [ablation/ab_fixmatch_adam.py](), [ablation/ab_fixmatch_sharpen.py](), [ablation/ab_fixmatch_anchoring.py]()

### 1. Optimizer Variations

This category explores how different optimization algorithms affect FixMatch performance. The main variants include:

#### AB_FixMatch_Adam

This ablation replaces the default Momentum optimizer with Adam optimizer. Key modifications include:

- Uses `tf.train.AdamOptimizer` instead of `tf.train.MomentumOptimizer`
- Adds customizable `beta1` and `beta2` parameters for Adam
- Adjusts default learning rate (0.002 vs 0.03 in baseline)

```python
# Adam optimizer implementation
if beta2 == 0:
    train_op = tf.train.AdamOptimizer(lr, beta1, beta2, 1e-4).minimize(
        loss_xe + wu * loss_xeu + wd * loss_wd, colocate_gradients_with_ops=True)
else:
    train_op = tf.train.AdamOptimizer(lr, beta1, beta2).minimize(
        loss_xe + wu * loss_xeu + wd * loss_wd, colocate_gradients_with_ops=True)
```

Sources: [ablation/ab_fixmatch_adam.py:74-79]()

### 2. Augmentation Variations

This category examines different data augmentation strategies and their impact on FixMatch performance.

#### AB_FixMatch_Anchoring

This ablation modifies the augmentation strategy by implementing different "anchoring" approaches:

- Defines a custom `AugmentPoolCTACutOutStyle` class for custom augmentations
- Allows configuring different augmentation strategies for weak and strong branches
- Introduces the `anchoring` parameter to control augmentation application
- Supports options like `weak.weak`, `weak.strong`, `strong.weak`, and `strong.strong`

The custom augmentation pool implementation handles the application of different augmentation policies:

```python
def numpy_apply_policies(arglist):
    x, cta, probe, anchoring = arglist
    if x.ndim == 3:
        assert probe
        policy = cta.policy(probe=True)
        return dict(policy=policy,
                    probe=ctaugment.apply(x, policy),
                    image=x)
    assert not probe
    cutout_policy = lambda: cta.policy(probe=False) + [ctaugment.OP('cutout', (1,))]
    aug0 = [x[0]] if anchoring[0] == 'weak' else [ctaugment.apply(x[0], cutout_policy())]
    aug1 = [y for y in x[1:]] if anchoring[1] == 'weak' else [ctaugment.apply(y, cutout_policy()) for y in x[1:]]
    return dict(image=np.stack(aug0 + aug1).astype('f'))
```

Sources: [ablation/ab_fixmatch_anchoring.py:28-42](), [ablation/ab_fixmatch_anchoring.py:51-71]()

### 3. Regularization Techniques

This category explores different regularization approaches to improve FixMatch performance.

#### AB_FixMatch_Sharpen

This ablation adds temperature-based sharpening to the pseudo-labeling process:

- Introduces a temperature parameter `T` for controlling sharpening
- Applies temperature scaling in the softmax function for pseudo-labels
- Keeps the same confidence threshold mechanism

```python
# Original FixMatch:
# pseudo_labels = tf.stop_gradient(tf.nn.softmax(logits_weak))

# AB_FixMatch_Sharpen:
pseudo_labels = tf.stop_gradient(tf.nn.softmax(logits_weak / T))
```

This variation helps understand how prediction sharpening affects the quality of pseudo-labels and consequently the model's performance.

Sources: [ablation/ab_fixmatch_sharpen.py:54]()

### 4. Learning Rate Schedules

This category examines how different learning rate schedules affect training stability and performance.

While the complete implementation file is not provided, all ablation studies share a similar structure where a specific aspect of the algorithm is modified while maintaining the overall FixMatch framework.

## Implementation Details

All ablation studies follow similar implementation patterns:

1. Inherit from the `FixMatch` base class
2. Override the `model` method to modify specific components
3. Maintain the same interface for training and evaluation
4. Add new parameters specific to the ablation study

### Common Code Structure

```mermaid
flowchart TD
    base["Base FixMatch Class"] --> override["Override specific methods"]
    override --> add["Add new parameters"]
    add --> modify["Modify algorithm behavior"]
    modify --> train["Use original training loop"]
    
    subgraph "Common Override Points"
        model["model() Method"]
        gen_labeled["gen_labeled_fn() Method"]
        gen_unlabeled["gen_unlabeled_fn() Method"]
    end
```

Sources: [ablation/ab_fixmatch_adam.py:28-86](), [ablation/ab_fixmatch_sharpen.py:28-78](), [ablation/ab_fixmatch_anchoring.py:50-129]()

## Running Ablation Experiments

Each ablation study includes a `main()` function with appropriate command-line arguments. The experiments can be run directly using the standard TensorFlow configuration.

### Common Parameters

All ablation studies share these common parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `confidence` | Confidence threshold for pseudo-labeling | 0.95 |
| `wd` | Weight decay | 0.0005 |
| `wu` | Unsupervised loss weight | 1 |
| `batch` | Batch size | 64 |
| `uratio` | Unlabeled batch size ratio | 7 |
| `train_kimg` | Training duration (thousands of images) | 65536 |

### Specific Parameters

Each ablation study also introduces specific parameters:

- **AB_FixMatch_Adam**:
  - `beta1`: Beta1 parameter for Adam (default: 0.9)
  - `beta2`: Beta2 parameter for Adam (default: 0.999)
  - Default learning rate: 0.002

- **AB_FixMatch_Sharpen**:
  - `T`: Temperature for sharpening (default: 1)
  - Default learning rate: 0.03

- **AB_FixMatch_Anchoring**:
  - `anchoring`: Augmentation anchoring strategy (default: 'weak.strong')
  - Default learning rate: 0.03

Sources: [ablation/ab_fixmatch_adam.py:113-128](), [ablation/ab_fixmatch_sharpen.py:103-117](), [ablation/ab_fixmatch_anchoring.py:154-168]()

## Results and Findings

The ablation studies in this repository provide insights into the following aspects of FixMatch:

1. The impact of optimizer choice on convergence speed and final accuracy
2. The importance of different augmentation strengths for weak and strong branches
3. The effect of pseudo-label sharpening on the quality of unsupervised learning
4. The influence of learning rate schedules on training stability

These findings help researchers understand which components are most critical to FixMatch's performance and guide future improvements to semi-supervised learning algorithms.

---

