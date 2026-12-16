<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/l2p · page 8 Advanced Topics · fetched 2026-11-24 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libml/input_pipeline.py](libml/input_pipeline.py)
- [train_continual.py](train_continual.py)

</details>



This page covers advanced usage patterns and customization options for the L2P/DualPrompt repository. These topics are intended for users who want to extend the codebase with custom datasets, utilize experience replay strategies, manage checkpoints across continual learning experiments, or monitor training with advanced visualization techniques.

For basic configuration options, see [Common Configuration Parameters](#7.3). For dataset-specific setup instructions, see [Benchmarks and Datasets](#6).

## Replay Buffer

The replay buffer implements experience replay for continual learning, allowing the model to revisit examples from previous tasks during training on new tasks. This mechanism helps mitigate catastrophic forgetting by maintaining a memory of past experiences.

### Architecture and Integration

```mermaid
graph TD
    subgraph "Training Loop"
        TRAIN["train_and_evaluate_per_task<br/>[train_continual.py:498]"]
        STEP["train_step<br/>[train_continual.py:166]"]
    end
    
    subgraph "Replay Buffer Components"
        RB["ReplayBuffer<br/>[libml.continual_buffer]"]
        GEN["gen_batch_index()<br/>Generate sample indices"]
        ADD["add_example()<br/>Store new examples"]
        GET["get_random_batch()<br/>Retrieve past examples"]
    end
    
    subgraph "Data Flow"
        CURRENT["Current Task Batch"]
        STORED["Stored Examples<br/>from Previous Tasks"]
        MIXED["Mixed Batch:<br/>Current + Past"]
    end
    
    CONFIG["config.continual.replay<br/>Configuration"]
    
    CONFIG --> TRAIN
    TRAIN --> RB
    RB --> GEN
    
    CURRENT --> ADD
    ADD --> RB
    
    RB --> GET
    STORED --> GET
    GET --> MIXED
    CURRENT --> MIXED
    MIXED --> STEP
    
    style RB fill:#f9f9f9
    style TRAIN fill:#f9f9f9
```

**Replay Buffer Integration in Training Pipeline**

The replay buffer is conditionally instantiated based on the `config.continual.replay` setting and integrates directly into the training loop for each task.

**Sources:** [train_continual.py:961-967](), [train_continual.py:696-765]()

### Configuration and Usage

The replay buffer is enabled through configuration parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `config.continual.replay` | dict | Master switch; if present, enables replay |
| `config.continual.replay.include_new_task` | bool | Whether to include current task in replay sampling |
| `config.continual.replay.logits_replay` | bool | Store logits instead of raw examples (optional) |
| `config.continual.replay_no_mask` | bool | Apply class masking only to current task batch |
| `config.continual.replay_reverse_mask` | bool | Apply reverse masking to replay batch |

**Sources:** [train_continual.py:961-967]()

### Buffer Operations During Training

```mermaid
sequenceDiagram
    participant TL as Training Loop
    participant RB as ReplayBuffer
    participant TS as train_step
    
    Note over TL,RB: Task 0 Training
    TL->>RB: gen_batch_index(num_samples, batch_size)
    loop Each Training Step
        TL->>TL: Get current batch
        TL->>RB: add_example(task_id=0, step, batch)
        TL->>TS: Forward/backward with current batch only
    end
    
    Note over TL,RB: Task 1+ Training
    TL->>RB: gen_batch_index(num_samples, batch_size)
    loop Each Training Step
        TL->>TL: Get current batch
        TL->>RB: add_example(task_id, step, batch)
        TL->>RB: get_random_batch(batch_size, include_new_task)
        Note over TL: Concatenate current + replay batches
        TL->>TS: Forward/backward with mixed batch
    end
```

**Replay Buffer Operation Sequence**

The buffer generates batch indices at the start of each task, stores examples during training, and provides random samples from previous tasks when `task_id > 0`.

**Sources:** [train_continual.py:696-765]()

### Buffer Storage and Retrieval

The replay buffer stores examples during the first `num_savable_steps` of each task:

```python
# From train_continual.py:696-700
if replay_buffer:
    replay_buffer.gen_batch_index(
        num_total_samples=class_stats_list[task_id][0],
        per_device_bs=config.per_device_batch_size)
    num_savable_steps = class_stats_list[task_id][0] // global_batch_size
```

Examples are added when `relative_step < num_savable_steps`:

```python
# From train_continual.py:749-750
if replay_buffer and (relative_step < num_savable_steps):
    replay_buffer.add_example(task_id, relative_step, batch)
```

During subsequent tasks, examples are retrieved and concatenated with current task batches:

```python
# From train_continual.py:752-762
if replay_buffer and (task_id > 0) and (not review_trick):
    replay_batch = replay_buffer.get_random_batch(
        config.per_device_batch_size,
        config.continual.replay.include_new_task)
    # concatenate them through the batch_size axis
    image_concat = np.concatenate(
        [batch["image"], replay_batch["image"]], axis=1)
    label_concat = np.concatenate(
        [batch["label"], replay_batch["label"]], axis=1)
```

**Sources:** [train_continual.py:696-762]()

### Review Trick

The repository implements a "review trick" where after training on the current task, the model performs additional training steps using only replay buffer samples:

| Configuration | Purpose |
|---------------|---------|
| `config.continual.review_trick` | Enable post-task review phase |
| `config.continual.num_review_steps` | Number of review steps (-1 for automatic) |
| `config.continual.num_review_epochs` | Number of review epochs |
| `config.review_last_only` | Only review before final task |

The review phase uses a separate training configuration without class masking:

**Sources:** [train_continual.py:616-630](), [train_continual.py:711-731](), [train_continual.py:763-765]()

---

## Custom Datasets

Adding custom datasets to the continual learning pipeline requires implementing dataset loading, preprocessing, and splitting logic. The repository provides multiple strategies for creating continual learning benchmarks from standard datasets.

### Dataset Integration Pipeline

```mermaid
flowchart TD
    subgraph "Dataset Definition"
        TFDS["TFDS Dataset<br/>or Custom Builder"]
        CONFIG["Dataset Config<br/>config.dataset"]
    end
    
    subgraph "Pipeline Functions"
        GET_FNS["get_dataset_fns()<br/>[input_pipeline.py:78]"]
        CREATE_DS["create_datasets()<br/>[input_pipeline.py:516]"]
        FILTER["class_filter()<br/>[input_pipeline.py:599]"]
    end
    
    subgraph "Split Strategies"
        CONT["create_continual_datasets()<br/>[input_pipeline.py:615]<br/>Split by class"]
        SPLIT_IMR["create_split_imagenet_r()<br/>[input_pipeline.py:657]<br/>ImageNet-R splits"]
        FIVE_DS["create_5datasets()<br/>[input_pipeline.py:786]<br/>Different datasets as tasks"]
        CORE["create_core50()<br/>[input_pipeline.py:844]<br/>Session-based splits"]
        GAUSS["create_gaussian_cifar100()<br/>[input_pipeline.py:942]<br/>Overlapping class distribution"]
    end
    
    subgraph "Output"
        TRAIN_LIST["train_ds_list"]
        EVAL_LIST["eval_ds_list"]
        STATS["class_stats_list"]
        MASKS["class_mask_list"]
    end
    
    TFDS --> GET_FNS
    CONFIG --> GET_FNS
    GET_FNS --> CREATE_DS
    
    CREATE_DS --> FILTER
    FILTER --> CONT
    FILTER --> SPLIT_IMR
    
    CONT --> TRAIN_LIST
    SPLIT_IMR --> TRAIN_LIST
    FIVE_DS --> TRAIN_LIST
    CORE --> TRAIN_LIST
    GAUSS --> TRAIN_LIST
    
    TRAIN_LIST --> EVAL_LIST
    EVAL_LIST --> STATS
    STATS --> MASKS
    
    style GET_FNS fill:#f9f9f9
    style CREATE_DS fill:#f9f9f9
```

**Custom Dataset Integration Flow**

The pipeline transforms raw datasets into continual learning benchmarks through filtering, splitting, and preprocessing operations.

**Sources:** [libml/input_pipeline.py:78-513](), [libml/input_pipeline.py:516-597]()

### Adding a New Dataset

To add a new dataset, extend the `get_dataset_fns` function in [libml/input_pipeline.py:78-513](). The function returns preprocessing functions and dataset metadata:

**Key Components to Define:**

1. **Dataset Builder**: TFDS builder or custom builder from directory
2. **Train/Test Splits**: Define split names and read instructions
3. **Preprocessing Functions**: `preprocess_fn` and `eval_preprocess_fn`
4. **Normalization**: Mean/std statistics for the dataset
5. **Image Dimensions**: Input size and crop size
6. **Batch Processing**: Optional mixup/cutmix augmentation

**Example Pattern (MNIST-style datasets):**

```python
# From input_pipeline.py:322-407
elif "mnist" in config.dataset:
    assert config.dataset in ("mnist", "kmnist", "fashion_mnist", "not_mnist")
    # For custom datasets like not_mnist
    if config.dataset == "not_mnist":
        root_path = "PATH_TO_NOT_MNIST"
        dataset_builder = tfds.builder_from_directory(
            os.path.join(root_path, config.dataset, "1.0.0"))
    else:
        dataset_builder = tfds.builder(config.dataset)
        dataset_builder.download_and_prepare()
    
    # Define train/test splits
    train_split_name = f"train[:{subsample_rate}%]" if subsample_rate > 0 else "train"
    train_split = deterministic_data.get_read_instruction_for_host(
        train_split_name, dataset_info=dataset_builder.info)
    test_split_name = f"test[:{subsample_rate}%]" if subsample_rate > 0 else "test"
```

**Sources:** [libml/input_pipeline.py:322-407]()

### Class Filtering for Task Creation

The `class_filter` function enables creating tasks by filtering specific classes:

```python
# From input_pipeline.py:599-612
def class_filter(x, allowed_labels):
    """Filter function to keep only specific classes in a dataset."""
    label = x["label"]
    isallowed = tf.equal(allowed_labels, tf.cast(label, allowed_labels.dtype))
    reduced = tf.reduce_sum(tf.cast(isallowed, tf.float32))
    return tf.greater(reduced, tf.constant(0.))
```

This filter is applied when creating datasets:

```python
# From input_pipeline.py:640-641
allowed_labels = tf.constant(class_order[allowed_classes])
filter_fn = functools.partial(class_filter, allowed_labels=allowed_labels)
```

**Sources:** [libml/input_pipeline.py:599-612](), [libml/input_pipeline.py:640-641]()

### Custom Continual Learning Splits

#### Strategy 1: Class-Based Splits

The `create_continual_datasets` function splits a single dataset by classes:

```python
# From input_pipeline.py:615-654
def create_continual_datasets(config, data_rng, task_id):
    # Determine class order
    class_order = np.arange(num_tasks * num_classes_per_task)
    if rand_seed >= 0:
        class_order = np.random.permutation(class_order)
    
    # Select classes for this task
    allowed_classes = np.arange(task_id * num_classes_per_task,
                                (task_id + 1) * num_classes_per_task)
    class_mask = class_order[allowed_classes]
    allowed_labels = tf.constant(class_order[allowed_classes])
    
    # Create filtered dataset
    filter_fn = functools.partial(class_filter, allowed_labels=allowed_labels)
    info, train_ds, eval_ds = create_datasets(config, data_rng, filter_fn)
```

**Sources:** [libml/input_pipeline.py:615-654]()

#### Strategy 2: Different Datasets as Tasks

The `create_5datasets` function uses different datasets as sequential tasks:

```python
# From input_pipeline.py:786-840
def create_5datasets(config, rng):
    dataset_list = config.get("dataset_list", 
        ["cifar10", "mnist", "svhn_cropped", "not_mnist", "fashion_mnist"])
    
    for i, dataset in enumerate(dataset_list):
        config.dataset = dataset_list[i]
        info, train_ds, eval_ds = create_datasets(
            config, data_rng, 
            label_offset=int(i * 10),  # Offset labels to avoid conflicts
            subsample_rate=subsample_rate)
        
        class_mask = np.arange(i * 10, (i + 1) * 10)
```

**Label offsetting** prevents class conflicts between datasets.

**Sources:** [libml/input_pipeline.py:786-840]()

#### Strategy 3: Gaussian Class Scheduling

The `create_gaussian_cifar100` function creates overlapping tasks with Gaussian class distributions:

```python
# From input_pipeline.py:896-939
def gaussian_schedule(rng, num_classes=100, num_tasks=200, 
                     step_per_task=5, random_label=False):
    # Each class appears according to a Gaussian distribution
    peak_every = schedule_length // num_classes
    width = 50  # Gaussian width
    peaks = range(peak_every // 2, schedule_length, peak_every)
    
    for ep_no in range(0, schedule_length // episode_length):
        lbls = []
        for j in range(len(peaks)):
            peak = peaks[j]
            p = gaussian(peak, width, ep_no * episode_length)
            add = jax.random.bernoulli(rng2, p=p)
            if add:
                lbls.append(int(labels[j]))
        
        episode = {"label_set": np.array(lbls), "n_batches": episode_length}
        schedule.append(episode)
```

Each task contains a subset of classes sampled from Gaussian distributions centered at different points in the schedule.

**Sources:** [libml/input_pipeline.py:896-939](), [libml/input_pipeline.py:942-984]()

### Label Mapping for ImageNet-R

ImageNet-R requires special label mapping because it uses a subset of ImageNet classes:

```python
# From input_pipeline.py:441-448
if config.dataset == "imagenet_r":
    label_augment_last_dim = tf.expand_dims(features["label"], -1)
    converted_label = tf.gather_nd(
        IR_LABEL_MAP_TF,
        label_augment_last_dim)  # Converts to 0-199 range
    features["label"] = converted_label
```

The mapping is defined in `helper/imagenet_r.py` and imported at [libml/input_pipeline.py:29-30]().

**Sources:** [libml/input_pipeline.py:441-448](), [libml/input_pipeline.py:29-30]()

### Custom Dataset Checklist

To add a new dataset to the continual learning pipeline:

| Step | Action | File Location |
|------|--------|---------------|
| 1 | Add dataset case to `get_dataset_fns` | [input_pipeline.py:78-513]() |
| 2 | Define dataset builder (TFDS or custom) | Within `get_dataset_fns` |
| 3 | Specify train/test splits | Within dataset case |
| 4 | Define preprocessing functions | Use existing templates or create new |
| 5 | Set normalization parameters (mean/std) | Within dataset case |
| 6 | Create splitting function if needed | New function like `create_*` |
| 7 | Update `get_train_eval_components` | [train_continual.py:873-921]() |
| 8 | Define `num_total_class` for new dataset | [train_continual.py:914-920]() |

**Sources:** [libml/input_pipeline.py:78-513](), [train_continual.py:873-921]()

---

## Checkpoint Management

Checkpoint management in the L2P/DualPrompt repository handles loading pretrained models, saving intermediate states during continual learning, and adapting parameters across different model architectures.

### Checkpoint Loading Architecture

```mermaid
graph TD
    subgraph "Checkpoint Sources"
        PRETRAIN["Pretrained ViT<br/>config.init_checkpoint<br/>ViT-B_16.npz"]
        TASK_CKPT["Task Checkpoints<br/>workdir/checkpoints_task{i}"]
    end
    
    subgraph "Loading Functions"
        LOAD_PRETRAIN["load_pretrained()<br/>[utils_vit.py]"]
        LOAD_CUSTOM["load_and_custom_init_checkpoint()<br/>[utils.py]"]
        RESTORE["ckpt.restore_or_initialize()<br/>[train_continual.py:657]"]
    end
    
    subgraph "Adaptation Steps"
        RESCALE["rescale_position_embedding()<br/>Adapt to different input sizes"]
        REPLACE["replace_prompt_pool()<br/>Update prompt parameters"]
        TRANSFER["transfer_weights()<br/>Copy learned prompts"]
    end
    
    subgraph "Model State"
        INIT_STATE["Initial TrainState<br/>Random initialization"]
        ADAPTED_STATE["Adapted State<br/>With pretrained weights"]
        TASK_STATE["Task State<br/>Continual learning state"]
    end
    
    PRETRAIN --> LOAD_PRETRAIN
    PRETRAIN --> LOAD_CUSTOM
    TASK_CKPT --> RESTORE
    
    LOAD_PRETRAIN --> RESCALE
    LOAD_CUSTOM --> RESCALE
    RESCALE --> REPLACE
    REPLACE --> TRANSFER
    
    INIT_STATE --> LOAD_PRETRAIN
    INIT_STATE --> LOAD_CUSTOM
    LOAD_PRETRAIN --> ADAPTED_STATE
    LOAD_CUSTOM --> ADAPTED_STATE
    RESTORE --> TASK_STATE
    
    style LOAD_PRETRAIN fill:#f9f9f9
    style LOAD_CUSTOM fill:#f9f9f9
    style RESTORE fill:#f9f9f9
```

**Checkpoint Loading and Adaptation Flow**

The system supports loading pretrained models at initialization and restoring task-specific checkpoints during continual learning.

**Sources:** [train_continual.py:948-950](), [train_continual.py:651-658]()

### Loading Pretrained Models

Pretrained ViT models are loaded at the start of training:

```python
# From train_continual.py:948-950
if config.get("init_checkpoint"):
    state = utils.load_and_custom_init_checkpoint(
        config=config, init_state=state)
```

The `config.init_checkpoint` parameter specifies the path to the pretrained model file (typically `ViT-B_16.npz`).

**Sources:** [train_continual.py:948-950]()

### Position Embedding Rescaling

When using pretrained models with different input sizes, position embeddings must be rescaled. This is handled in `libml/utils_vit.py`:

**Rescaling Logic:**

1. Extract pretrained position embeddings
2. Calculate scaling factor based on grid sizes
3. Reshape to 2D grid
4. Use bilinear interpolation to resize
5. Reshape back to 1D sequence

The position embedding is a tensor of shape `[1, num_patches + 1, hidden_dim]` where the first position is the class token. When input size changes (e.g., from 224×224 to 384×384), the spatial grid changes and embeddings need interpolation.

**Sources:** Referenced in overall checkpoint loading flow

### Task-Specific Checkpoint Saving

Each task creates its own checkpoint directory:

```python
# From train_continual.py:651-658
checkpoint_dir = os.path.join(workdir, f"checkpoints_task{task_id}")

if (not config.save_last_ckpt_only) or (
    config.save_last_ckpt_only and
    (task_id == (config.continual.num_tasks - 1))):
    ckpt = checkpoint.MultihostCheckpoint(checkpoint_dir, max_to_keep=2)
    state = ckpt.restore_or_initialize(state)
```

**Configuration Options:**

| Parameter | Purpose |
|-----------|---------|
| `config.save_last_ckpt_only` | Only save checkpoint for final task |
| `config.checkpoint_every_steps` | Checkpoint frequency |
| `max_to_keep=2` | Keep only last 2 checkpoints |

**Sources:** [train_continual.py:651-658](), [train_continual.py:859-865]()

### Optimizer Reinitialization

Optimizers are reinitialized between tasks when `config.reinit_optimizer` is enabled:

```python
# From train_continual.py:537-548
if task_id > 0 and config.reinit_optimizer:
    optimizer = create_optimizer(config, state.optimizer.target)
    state = state.replace(optimizer=optimizer)
    
    if config.continual.get("weights_transfer"):
        param_dict = state.optimizer.target
        transferred_weights = utils.transfer_weights(
            config, param_dict, task_id,
            kernel_only=config.continual.get("kernel_only"))
        optimizer = optimizer.replace(target=transferred_weights)
        state = state.replace(optimizer=optimizer)
```

This clears optimizer momentum/history when starting a new task.

**Sources:** [train_continual.py:537-548]()

### Prompt Parameter Transfer

When using shared prompt pools, learned prompts are transferred to new prompt slots:

```python
# From train_continual.py:551-570
if config.prompt_pool and config.prompt_pool_param.shared_prompt_pool:
    if task_id > 0:
        prev_start = (task_id - 1) * config.prompt_pool_param.top_k
        prev_end = task_id * config.prompt_pool_param.top_k
        cur_start = prev_end
        cur_end = (task_id + 1) * config.prompt_pool_param.top_k
        
        param_dict = state.optimizer.target
        prompt_pool_para = param_dict["prompt_pool"]["prompt"]
        
        if config.use_prefix_tune_for_e_prompt:
            prompt_pool_para = prompt_pool_para.at[:, :, cur_start:cur_end].set(
                prompt_pool_para[:, :, prev_start:prev_end])
        else:
            prompt_pool_para = prompt_pool_para.at[:, cur_start:cur_end].set(
                prompt_pool_para[:, prev_start:prev_end])
        
        param_dict, _ = utils.replace_prompt_pool(param_dict, prompt_pool_para)
        state = utils.state_with_new_param(state, param_dict)
```

This initialization strategy helps new prompts start from previously learned representations.

**Sources:** [train_continual.py:551-570]()

### Prompt Key Transfer

Similarly, prompt keys are transferred when `shared_prompt_key` is enabled:

```python
# From train_continual.py:573-584
if config.prompt_pool and config.prompt_pool_param.prompt_key and config.prompt_pool_param.shared_prompt_key:
    if task_id > 0:
        param_dict = state.optimizer.target
        prompt_key_para = param_dict["prompt_pool"]["key"]
        prompt_key_para = prompt_key_para.at[cur_start:cur_end].set(
            prompt_key_para[prev_start:prev_end])
        param_dict, _ = utils.replace_prompt_key(param_dict, prompt_key_para)
        state = utils.state_with_new_param(state, param_dict)
```

**Sources:** [train_continual.py:573-584]()

### Parameter Freezing

Certain parameters can be frozen during training using the `freeze_part` configuration:

```python
# From train_continual.py:85-103
if (not config.get("freeze_part")) or config.get("optim_wd_ignore"):
    optimizer = opt_def.create(params)
else:
    freeze_part = config.freeze_part
    p_normal = flax.optim.ModelParamTraversal(
        lambda path, _: not any([i in path for i in freeze_part]))
    p_freeze = flax.optim.ModelParamTraversal(
        lambda path, _: any([i in path for i in freeze_part]))
    
    p_normal_opt = flax.optim.Adam(weight_decay=config.weight_decay)
    p_freeze_opt = flax.optim.Adam(weight_decay=0)
    
    opt_def = flax.optim.MultiOptimizer(
        (p_normal, p_normal_opt),
        (p_freeze, p_freeze_opt))
    optimizer = opt_def.create(params)
```

The MultiOptimizer applies different learning rates to frozen parameters (0 learning rate effectively freezes them).

**Sources:** [train_continual.py:85-103]()

### Checkpoint Loading for CLS Features

When using pretrained CLS features as keys for prompt selection, a separate model instance is loaded:

```python
# From train_continual.py:969-984
if config.get("prompt_pool_param"):
    if config.prompt_pool_param.embedding_key == "cls":
        original_model_cls, original_model_config = vit.create_original_vit(
            config.model_name)
        original_vit_model = functools.partial(
            original_model_cls, num_classes=num_total_class)
        
        original_vit_init_param = original_vit_model(train=False).init(
            model_rng, jnp.ones(train_ds.element_spec["image"].shape[1:]))
        
        original_vit_params = utils_vit.load_pretrained(
            pretrained_path=config.init_checkpoint,
            init_params=original_vit_init_param["params"],
            model_config=original_model_config)
```

This keeps the original ViT frozen for extracting CLS features.

**Sources:** [train_continual.py:969-984]()

---

## Visualization and Monitoring

The repository integrates TensorBoard for comprehensive monitoring of continual learning experiments, tracking metrics across tasks, evaluating forgetting, and visualizing prompt selection patterns.

### Metrics Collection Flow

```mermaid
sequenceDiagram
    participant Train as train_step
    participant Eval as evaluate_tasks_till_now
    participant Metrics as EvalMetrics/TrainMetrics
    participant Writer as metric_writers
    participant TB as TensorBoard
    
    Note over Train,Metrics: Training Phase
    loop Each Step
        Train->>Metrics: gather_from_model_output<br/>(loss, logits, labels, lr)
        Metrics->>Metrics: Accumulate metrics
    end
    
    Train->>Writer: write_scalars<br/>(train_summary_step, train_metrics)
    
    Note over Eval,TB: Evaluation Phase
    loop Each Task (0 to current)
        Eval->>Metrics: eval_step returns<br/>EvalMetrics_list[task_id]
        Metrics->>Metrics: Merge metrics across batches
    end
    
    Eval->>Writer: write_scalars<br/>(accuracy_i for each task)
    Eval->>Writer: write_scalars<br/>(avg_acc, forgetting, backward)
    Eval->>Writer: write_histograms<br/>(prompt_idx distributions)
    
    Writer->>TB: Flush metrics to disk
    TB->>TB: Display in TensorBoard UI
```

**Metrics Collection and Writing Pipeline**

The system collects training and evaluation metrics at different frequencies and aggregates them for TensorBoard visualization.

**Sources:** [train_continual.py:329-335](), [train_continual.py:816-857]()

### Training Metrics

Training metrics are collected and written at each epoch:

**TrainMetrics Collection:**

```python
# From train_continual.py:156-164
@flax.struct.dataclass
class TrainMetrics(metrics.Collection):
    train_accuracy: metrics.Accuracy
    learning_rate: metrics.LastValue.from_output("learning_rate")
    loss: metrics.Average.from_output("loss")
    loss_std: metrics.Std.from_output("loss")
    l2_grads: metrics.Average.from_output("l2_grads")
```

Metrics are gathered from model outputs:

```python
# From train_continual.py:329-335
metrics_update = TrainMetrics.gather_from_model_output(
    loss=loss,
    logits=logits,
    labels=u_labels,
    learning_rate=lr,
    l2_grads=l2_g)
```

**Writing Schedule:**

```python
# From train_continual.py:798-802
if (relative_step % summary_step_div == 0) or is_last_step:
    train_summary_step = relative_step // summary_step_div + task_id * config.num_epochs
    writer.write_scalars(train_summary_step, train_metrics.compute())
    writer.write_scalars(train_summary_step, {"task_id": task_id})
```

**Sources:** [train_continual.py:156-164](), [train_continual.py:329-335](), [train_continual.py:798-802]()

### Evaluation Metrics

Evaluation metrics are collected for all tasks seen so far:

**EvalMetrics Structure:**

```python
# From train_continual.py:149-154
@flax.struct.dataclass
class EvalMetrics(metrics.Collection):
    accuracy: metrics.Accuracy
    eval_loss: metrics.Average.from_output("loss")
```

The system maintains separate metrics for each task using `EvalMetrics_list`:

```python
# From train_continual.py:408-413
metrics_update = EvalMetrics_list[task_id].gather_from_model_output(
    logits=logits,
    labels=batch["label"],
    loss=loss,
    mask=batch.get("mask"),
)
```

**Sources:** [train_continual.py:149-154](), [train_continual.py:408-413]()

### Accuracy Matrix and Forgetting Metrics

The accuracy matrix tracks performance on all previous tasks after each new task:

```python
# From train_continual.py:956-958
acc_matrix = np.zeros(
    (config.continual.num_tasks, config.continual.num_tasks))
```

**Matrix Structure:**

```
       Task 0  Task 1  Task 2  ...  Task N
Task 0  acc00   acc01   acc02  ...  acc0N
Task 1          acc11   acc12  ...  acc1N
Task 2                  acc22  ...  acc2N
...
Task N                              accNN
```

Where `acc_matrix[i, j]` is the accuracy on task `i` after training on task `j`.

**Computing Forgetting Metrics:**

```python
# From train_continual.py:842-857
for i, eval_metrics in enumerate(eval_metrics_list):
    res_to_write = eval_metrics.compute()
    acc_matrix[i, task_id] = res_to_write[f"accuracy_{i}"]

diagonal = np.diag(acc_matrix)
if task_id > 0:
    # Average forgetting: how much accuracy decreased from max
    forgetting = np.mean((np.max(acc_matrix, axis=1) - 
                         acc_matrix[:, task_id])[:task_id])
    
    # Backward transfer: change from diagonal
    backward = np.mean((acc_matrix[:, task_id] - diagonal)[:task_id])
    
    writer.write_scalars(summary_step, {
        "forgetting": forgetting,
        "backward": backward
    })

# Learning accuracy: average diagonal up to current task
learning_acc = np.mean(diagonal[:(task_id + 1)])
writer.write_scalars(summary_step, {"learning_acc": learning_acc})
```

**Metrics Definitions:**

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| **Learning Accuracy** | `mean(diagonal[0:t+1])` | Average end-of-task accuracy |
| **Forgetting** | `mean(max(acc[i,:]) - acc[i,t])` | Average accuracy drop from peak |
| **Backward Transfer** | `mean(acc[:,t] - diagonal)` | Change in past task accuracy after learning new tasks |
| **Average Accuracy** | `mean(acc[:,t])` | Current accuracy across all seen tasks |

**Sources:** [train_continual.py:842-857](), [train_continual.py:956-958]()

### Prompt Selection Histograms

When `config.prompt_histogram` is enabled, the system records which prompts are selected for each example:

```python
# From train_continual.py:414-416
if return_prompt_id:
    return metrics_update, res["prompt_idx"]
```

Histograms are written to TensorBoard:

```python
# From train_continual.py:829-832
for i, prompt_idx in enumerate(prompt_idx_list):
    writer.write_histograms(
        summary_step, {f"histogram_{i}": prompt_idx},
        {f"histogram_{i}": config.prompt_pool_param.pool_size})
```

This visualization shows the distribution of prompt usage across examples, helping identify:
- **Load balancing**: Are all prompts being used?
- **Task separation**: Do different tasks use different prompts?
- **Prompt specialization**: Do certain prompts dominate for specific tasks?

**Sources:** [train_continual.py:414-416](), [train_continual.py:829-832]()

### TensorBoard Configuration

The metric writer is initialized at the start of training:

```python
# From train_continual.py:952-954
writer = metric_writers.create_default_writer(
    workdir, just_logging=jax.process_index() > 0)
```

Hyperparameters are written on the first step:

```python
# From train_continual.py:686-687
if initial_step == 1:
    writer.write_hparams(dict(config))
```

**Viewing Metrics:**

To launch TensorBoard:

```bash
tensorboard --logdir=/path/to/workdir
```

**Sources:** [train_continual.py:952-954](), [train_continual.py:686-687]()

### Metric Writing Schedule

The system uses different writing schedules for training and evaluation:

```python
# From train_continual.py:608-614
if config.eval_every_steps == -1 or config.get("eval_per_epochs"):
    # Epoch-based evaluation
    eval_every_steps = steps_per_epoch * config.get("eval_per_epochs", 1)
    summary_step_div = steps_per_epoch
else:
    # Step-based evaluation
    eval_every_steps = config.eval_every_steps
    summary_step_div = 1
```

**Configuration Options:**

| Parameter | Purpose |
|-----------|---------|
| `config.eval_every_steps` | Steps between evaluations (-1 for epoch-based) |
| `config.eval_per_epochs` | Epochs between evaluations |
| `config.num_eval_steps` | Maximum evaluation steps per task (-1 for full dataset) |
| `config.eval_last_only` | Only evaluate after final task |
| `config.continual.eval_task_inc` | Use task-incremental masking during evaluation |

**Global Summary Step:**

```python
# From train_continual.py:46-47
# global variable for maintaining summary steps
summary_step = 0
```

The global `summary_step` increments at evaluation points to provide a consistent x-axis across tasks:

```python
# From train_continual.py:789-793
if (in_train_session and (step % eval_every_steps == 0)) or \
   (in_review_session and ((step - initial_step - num_train_steps + 1) % 
                           eval_every_review_steps == 0)):
    summary_step += 1
    write_flag = True
```

**Sources:** [train_continual.py:608-614](), [train_continual.py:789-793]()

### Key Visualizations in TensorBoard

**Scalars Tab:**
- `train_accuracy`: Training accuracy per epoch
- `learning_rate`: Current learning rate
- `loss` / `loss_std`: Training loss and standard deviation
- `l2_grads`: Gradient L2 norm
- `accuracy_0`, `accuracy_1`, ...: Accuracy on each task
- `avg_acc`: Average accuracy across all tasks
- `forgetting`: Average forgetting metric
- `backward`: Backward transfer metric
- `learning_acc`: Learning accuracy (diagonal of accuracy matrix)

**Histograms Tab:**
- `histogram_0`, `histogram_1`, ...: Prompt selection distributions per task

**HParams Tab:**
- All configuration parameters for experiment tracking

**Sources:** [train_continual.py:329-335](), [train_continual.py:834-857]()

---

