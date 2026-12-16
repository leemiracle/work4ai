<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/noisystudent · page 8 Advanced Topics · fetched 2026-11-24 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



This page covers advanced configuration and optimization techniques for Noisy Student Training. Topics include TPU-specific optimizations for memory efficiency and computational throughput, distributed training strategies for handling large-scale datasets, and hyperparameter configuration for different model sizes and datasets.

For basic training and evaluation workflows, see [Getting Started](#2). For model architecture details, see [EfficientNet Architecture](#7). For detailed API reference of command-line flags, see [Command-Line Arguments](#9.1).

## Overview of Advanced Configuration

The Noisy Student Training implementation includes several advanced features designed for large-scale distributed training on Google Cloud TPU infrastructure, though it also supports CPU/GPU execution. The key advanced topics are:

1. **TPU Optimization** - Memory and compute optimizations including bfloat16 precision, cross-replica batch normalization, and input transposition
2. **Distributed Training and Sharding** - Strategies for parallelizing prediction and filtering across multiple workers
3. **Hyperparameter Configuration** - Learning rate schedules, augmentation strategies, and unlabeled data ratios that scale with model size

## TPU-Specific Optimizations

### Mixed Precision Training with bfloat16

The codebase uses bfloat16 (Brain Floating Point) precision to reduce memory footprint and accelerate computation on TPUs. When `use_bfloat16=True`, model computations are performed in bfloat16 while accumulating gradients in float32 for numerical stability.

**bfloat16 Precision Flow**

```mermaid
graph TD
    Input["Input Images<br/>(float32)"]
    BFloat16Scope["tf.tpu.bfloat16_scope()"]
    ModelCompute["Model Forward Pass<br/>(bfloat16 activations)"]
    CastFloat32["tf.cast(logits, tf.float32)"]
    LossCompute["Loss Computation<br/>(float32)"]
    GradCompute["Gradient Computation<br/>(float32 accumulation)"]
    
    Input --> BFloat16Scope
    BFloat16Scope --> ModelCompute
    ModelCompute --> CastFloat32
    CastFloat32 --> LossCompute
    LossCompute --> GradCompute
```

The implementation wraps model building in a bfloat16 scope and casts outputs back to float32:

```python
if params['use_bfloat16']:
    with tf.tpu.bfloat16_scope():
        logits = tf.cast(build_model(), tf.float32)
else:
    logits = build_model()
```

Sources: [main.py:419-423](), [main.py:169-171]()

### Cross-Replica Batch Normalization

The `TpuBatchNormalization` class implements synchronized batch normalization across TPU cores. Instead of computing batch statistics independently on each core, it aggregates statistics across multiple replicas to improve normalization quality.

**Cross-Replica Batch Normalization Architecture**

```mermaid
graph TB
    subgraph "TPU Core 0"
        Input0["Input Batch 0"]
        LocalMean0["Shard Mean 0"]
        LocalVar0["Shard Variance 0"]
    end
    
    subgraph "TPU Core 1"
        Input1["Input Batch 1"]
        LocalMean1["Shard Mean 1"]
        LocalVar1["Shard Variance 1"]
    end
    
    subgraph "TPU Core N"
        InputN["Input Batch N"]
        LocalMeanN["Shard Mean N"]
        LocalVarN["Shard Variance N"]
    end
    
    CrossReplicaSum["tf.tpu.cross_replica_sum<br/>with group_assignment"]
    GroupMean["Group Mean<br/>E[X]"]
    GroupVar["Group Variance<br/>E[X²] - E[X]²"]
    Normalize["Normalize with<br/>group statistics"]
    
    LocalMean0 --> CrossReplicaSum
    LocalMean1 --> CrossReplicaSum
    LocalMeanN --> CrossReplicaSum
    
    LocalVar0 --> CrossReplicaSum
    LocalVar1 --> CrossReplicaSum
    LocalVarN --> CrossReplicaSum
    
    CrossReplicaSum --> GroupMean
    CrossReplicaSum --> GroupVar
    GroupMean --> Normalize
    GroupVar --> Normalize
```

The `TpuBatchNormalization._cross_replica_average` method computes variance using the identity: `Var[X] = E[X²] - E[X]²`

| Configuration | `num_shards_per_group` | Behavior |
|--------------|------------------------|----------|
| Small TPU (≤8 cores) | 1 | No cross-replica averaging (shard-local statistics) |
| Medium TPU (16-64 cores) | 8 | Average across 8 cores per group |
| Large TPU (>64 cores) | `num_shards // 8` | Adaptive grouping based on total cores |
| Manual Override | Set via `--num_shards_per_group` flag | User-specified grouping |

Sources: [utils.py:100-154](), [main.py:262-263]()

### Input Transposition Optimization

When `transpose_input=True` for TPU training, the data format is transformed from `NHWC` (batch, height, width, channels) to `HWCN` (height, width, channels, batch). This improves memory access patterns for TPU matrix units.

```python
if FLAGS.transpose_input and mode == tf.estimator.ModeKeys.TRAIN:
    image = tf.transpose(image, [3, 0, 1, 2])  # HWCN to NHWC
```

**Note**: The comment in the code appears reversed - the transpose actually converts from `NHWC` to `HWCN` during preprocessing, and the model internally handles the transposed layout.

Sources: [main.py:164-166](), [main.py:330-331]()

## Distributed Training and Sharding

### Multi-Worker Prediction Pipeline

For large datasets like ImageNet, prediction is distributed across multiple workers, each processing a subset of shards. The standard configuration uses **128 shards** split across workers.

**Distributed Prediction Architecture**

```mermaid
graph TB
    UnlabeledData["Unlabeled Dataset<br/>Split into 128 shards"]
    
    subgraph "Worker 0"
        Pred0["predict.sh --shard_id=0"]
        TPUEst0["TPUEstimator<br/>mode=predict"]
        Out0["train-info-00000-of-00128-*.tfrecord"]
    end
    
    subgraph "Worker 1"
        Pred1["predict.sh --shard_id=1"]
        TPUEst1["TPUEstimator<br/>mode=predict"]
        Out1["train-info-00001-of-00128-*.tfrecord"]
    end
    
    subgraph "Worker N"
        PredN["predict.sh --shard_id=127"]
        TPUEstN["TPUEstimator<br/>mode=predict"]
        OutN["train-info-00127-of-00128-*.tfrecord"]
    end
    
    UnlabeledData --> Pred0
    UnlabeledData --> Pred1
    UnlabeledData --> PredN
    
    Pred0 --> TPUEst0
    Pred1 --> TPUEst1
    PredN --> TPUEstN
    
    TPUEst0 --> Out0
    TPUEst1 --> Out1
    TPUEstN --> OutN
    
    Out0 --> Aggregate["Aggregation in<br/>filter_unlabel.py"]
    Out1 --> Aggregate
    OutN --> Aggregate
```

Each worker writes predictions to shard-specific files following the pattern: `train-info-{shard_id:05d}-of-{num_shards:05d}-{worker_id:05d}`.

Sources: [utils.py:439-444](), [utils.py:451-480]()

### Two-Phase Filtering Strategy

The filtering process uses a two-phase approach to handle distributed statistics collection and threshold calculation:

**Phase 1: Statistics Collection**

```mermaid
graph LR
    Shard0["Prediction Shard 0"]
    Shard1["Prediction Shard 1"]
    ShardN["Prediction Shard 127"]
    
    Stats0["filter_unlabel.py<br/>--only_get_stats=1<br/>--shard_id=0"]
    Stats1["filter_unlabel.py<br/>--only_get_stats=1<br/>--shard_id=1"]
    StatsN["filter_unlabel.py<br/>--only_get_stats=1<br/>--shard_id=127"]
    
    Prelim0["prelim_stats_0.json"]
    Prelim1["prelim_stats_1.json"]
    PrelimN["prelim_stats_127.json"]
    
    Shard0 --> Stats0
    Shard1 --> Stats1
    ShardN --> StatsN
    
    Stats0 --> Prelim0
    Stats1 --> Prelim1
    StatsN --> PrelimN
    
    Prelim0 --> Master["Master Job<br/>shard_id=0<br/>Aggregates statistics"]
    Prelim1 --> Master
    PrelimN --> Master
    
    Master --> Threshold["threshold.json<br/>Per-class cutoffs"]
```

**Phase 2: Filtering Execution**

```mermaid
graph LR
    Threshold["threshold.json"]
    
    Filter0["filter_unlabel.py<br/>--only_get_stats=0<br/>--shard_id=0"]
    Filter1["filter_unlabel.py<br/>--only_get_stats=0<br/>--shard_id=1"]
    FilterN["filter_unlabel.py<br/>--only_get_stats=0<br/>--shard_id=127"]
    
    Filtered0["Filtered TFRecords<br/>Shard 0"]
    Filtered1["Filtered TFRecords<br/>Shard 1"]
    FilteredN["Filtered TFRecords<br/>Shard 127"]
    
    Threshold --> Filter0
    Threshold --> Filter1
    Threshold --> FilterN
    
    Filter0 --> Filtered0
    Filter1 --> Filtered1
    FilterN --> FilteredN
```

The master job (always `shard_id=0`) aggregates preliminary statistics and calculates per-class confidence thresholds to ensure approximately equal samples per class.

Sources: Based on shell script patterns in ImageNet and SVHN workflows

### TPU Configuration Parameters

The `TPUEstimator` configuration exposes several parameters for distributed training:

| Parameter | Flag | Description | Typical Value |
|-----------|------|-------------|---------------|
| `num_shards` | `--num_tpu_cores` | Total TPU cores available | 8, 32, 128, 512 |
| `iterations_per_loop` | `--iterations_per_loop` | Steps per TPU loop before syncing | 1000 |
| `per_host_input_for_training` | N/A (hardcoded) | Input pipeline mode | `PER_HOST_V2` |
| `save_checkpoints_steps` | `--save_checkpoints_steps` | Checkpoint frequency | 1000 |

Sources: [main.py:719-742]()

## Hyperparameter Configuration

### Learning Rate Schedules

The `build_learning_rate` function in `utils.py` supports multiple decay strategies:

**Learning Rate Decay Strategies**

```mermaid
graph TD
    GlobalStep["global_step"]
    WarmupCheck{"step < warmup_steps?"}
    WarmupLR["Linear Warmup<br/>lr = initial_lr * step / warmup_steps"]
    
    DecayType{"lr_decay_type?"}
    ExpDecay["Exponential Decay<br/>lr = initial_lr * decay_factor^(step/decay_steps)"]
    CosDecay["Cosine Decay<br/>lr = 0.5 * initial_lr * (1 + cos(π * step / total_steps))"]
    ConstLR["Constant<br/>lr = initial_lr"]
    
    FinalLR["Final Learning Rate"]
    
    GlobalStep --> WarmupCheck
    WarmupCheck -->|Yes| WarmupLR
    WarmupCheck -->|No| DecayType
    
    DecayType -->|exponential| ExpDecay
    DecayType -->|cosine| CosDecay
    DecayType -->|constant| ConstLR
    
    WarmupLR --> FinalLR
    ExpDecay --> FinalLR
    CosDecay --> FinalLR
    ConstLR --> FinalLR
```

**Exponential Decay Configuration** (default for Noisy Student):
- `decay_factor=0.97` (hardcoded in `build_learning_rate`)
- `decay_epochs=2.4 * train_ratio` (default, unless `final_base_lr` is specified)
- Staircase decay: learning rate updates every `decay_steps = steps_per_epoch * decay_epochs`

**Learning Rate Scaling**: The base learning rate is scaled linearly with batch size:
```python
scaled_lr = base_learning_rate * (real_train_batch_size / 256.0)
```

Sources: [utils.py:39-74](), [main.py:563-584]()

### Optimizer Configuration

The `build_optimizer` function supports three optimizer types:

| Optimizer | Flag Value | Key Parameters | Typical Use Case |
|-----------|-----------|----------------|------------------|
| SGD | `sgd` | Learning rate only | Baseline experiments |
| Momentum | `momentum` | Learning rate, momentum=0.9 | Standard training |
| RMSProp | `rmsprop` (default) | Learning rate, decay=0.9, epsilon=0.001, momentum=0.9 | ImageNet training |

Sources: [utils.py:77-97]()

### Regularization Strategies

The codebase implements multiple regularization techniques that scale with model capacity:

**Regularization Configuration by Model Size**

| Model | Dropout Rate | Stochastic Depth | Weight Decay | Label Smoothing |
|-------|--------------|------------------|--------------|-----------------|
| EfficientNet-B0 | 0.2 (default) | 0.0-0.2 | 1e-5 | 0.1 |
| EfficientNet-B7 | 0.5 | 0.2-0.3 | 1e-5 | 0.1 |
| EfficientNet-L2 | 0.5 | 0.5 | 1e-5 | 0.1 |

These are controlled via command-line flags:
- `--dropout_rate`: Final output layer dropout
- `--stochastic_depth_rate`: Per-block drop probability (implemented via `utils.stochastic_depth`)
- `--weight_decay`: L2 regularization coefficient
- `--label_smoothing`: Smoothing parameter for cross-entropy loss

**Stochastic Depth Implementation**:
```python
def stochastic_depth(inputs, is_training, stochastic_depth_rate):
    if not is_training:
        return inputs
    keep_prob = 1.0 - stochastic_depth_rate
    random_tensor = keep_prob + tf.random_uniform([batch_size, 1, 1, 1])
    binary_tensor = tf.floor(random_tensor)
    output = tf.div(inputs, keep_prob) * binary_tensor
    return output
```

During training, each block is randomly dropped with probability `stochastic_depth_rate`, and outputs are scaled by `1 / keep_prob` to maintain expected values.

Sources: [main.py:377-380](), [main.py:183-196](), [utils.py:157-172]()

### Data Augmentation Configuration

Augmentation intensity scales with model size, controlled by `--augment_name` and `--randaug_mag`:

**Augmentation Strategy Mapping**

| Flag Setting | Augmentation Method | Typical Model Range | Magnitude |
|--------------|---------------------|---------------------|-----------|
| `augment_name=None` | Standard crop + flip | N/A | N/A |
| `augment_name=v1` | RandAugment | B0-B7, L2 | 10-27 |
| `remove_aug=True` | Center crop (no augmentation) | Evaluation only | N/A |

**RandAugment Parameters**:
- `--randaug_mag`: Magnitude of augmentation operations (0-30), default=27
- `--randaug_layer`: Number of augmentation operations to apply, default=2
- `--cutout_op`: Whether to include Cutout operation in RandAugment, default=True

Sources: [main.py:240-242](), [main.py:244-245](), [main.py:256-260](), [main.py:279]()

### Unlabeled Data Ratio Configuration

The ratio of unlabeled to labeled samples in each batch is controlled by `--unlabel_ratio`:

**Batch Composition**:
```
labeled_batch_size = train_batch_size
unlabeled_batch_size = train_batch_size * unlabel_ratio
total_batch_size = labeled_batch_size + unlabeled_batch_size
```

**Recommended Unlabeled Ratios by Model**:

| Model Size | Parameter Count | Unlabeled Ratio | Rationale |
|------------|----------------|-----------------|-----------|
| B0 | 5.3M | 1.0 (1:1) | Smaller models require less unlabeled data |
| B1-B4 | 7.8M - 19M | 2.0-3.0 (2:1 to 3:1) | Standard configuration |
| B5-B7 | 30M - 66M | 3.0-5.0 (3:1 to 5:1) | Larger models benefit from more unlabeled data |
| L2 | 480M | 5.0-7.0 (5:1 to 7:1) | Massive models require aggressive pseudo-labeling |

**Teacher Softmax Temperature**: Controls the "softness" of pseudo-labels via `--teacher_softmax_temp`:
- `-1` (default): Hard labels (one-hot encoding from argmax prediction)
- `> 0`: Soft labels with temperature scaling (e.g., `1.0`, `2.0`)

When using soft labels, the teacher probability distribution is scaled:
```python
scaled_prob = tf.pow(features['unl_probs'], 1 / teacher_softmax_temp)
unl_teacher_prob = scaled_prob / tf.reduce_sum(scaled_prob, axis=-1, keepdims=True)
```

Sources: [main.py:217-219](), [main.py:222-224](), [main.py:489-541]()

### Training Schedule Adjustment

The `--train_ratio` flag scales both training steps and decay epochs proportionally:

```python
if FLAGS.train_ratio != 1:
    FLAGS.train_last_step_num *= FLAGS.train_ratio
    FLAGS.train_steps *= FLAGS.train_ratio
    decay_epochs = 2.4 * FLAGS.train_ratio
```

For example, setting `--train_ratio=2.0` doubles the training duration, useful for:
- Fine-tuning with smaller learning rates
- Training larger models that require more iterations to converge
- Extending training when using high unlabeled ratios

Sources: [main.py:83-86](), [main.py:705-709](), [main.py:577]()

### Special TPU Batch Size Handling

On TPU, each core must process at least one labeled sample. When `train_batch_size < num_tpu_cores`, use `--label_data_sample_prob` to mask some labeled samples:

```python
if FLAGS.label_data_sample_prob != 1:
    random_mask = tf.floor(
        FLAGS.label_data_sample_prob + tf.random_uniform(tf.shape(lab_loss)))
    lab_loss = tf.reduce_mean(lab_loss * random_mask)
```

This enables effective batch sizes smaller than the number of TPU cores while maintaining the constraint that each core receives data.

Sources: [main.py:265-270](), [main.py:507-514]()

## Configuration Best Practices

### Memory Optimization Checklist

- ✓ Enable `--use_bfloat16=True` for TPU training (reduces memory by ~50%)
- ✓ Use `--transpose_input=True` on TPU for better memory access patterns
- ✓ Adjust `--num_shards_per_group` based on TPU pod size (typically 8 for medium pods)
- ✓ Set `--iterations_per_loop=1000` or higher to reduce host-TPU communication

### Distributed Training Checklist

- ✓ Use 128 shards for large-scale prediction (`num_shards=128` in shell scripts)
- ✓ Run filtering in two phases: statistics collection then actual filtering
- ✓ Ensure master job (`shard_id=0`) runs on a machine with sufficient memory for aggregation
- ✓ Configure checkpoint saving frequency to avoid I/O bottlenecks (`--save_checkpoints_steps`)

### Hyperparameter Tuning Checklist

- ✓ Scale learning rate linearly with batch size: `lr = base_lr * (batch_size / 256)`
- ✓ Increase dropout and stochastic depth for larger models (see table above)
- ✓ Use higher unlabeled ratios for larger models (1:1 for B0, 3:1+ for B5-B7)
- ✓ Start with hard pseudo-labels (`--teacher_softmax_temp=-1`), experiment with soft labels later
- ✓ Use RandAugment with magnitude 15-27, higher for larger models

Sources: [main.py:169-171](), [main.py:164-166](), [main.py:262-263](), [main.py:146-152]()

---

