<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_vision · page 5 Training and Evaluation Workflows · fetched 2026-11-24 -->

# Training and Evaluation Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/bit_i1k.py](big_vision/configs/bit_i1k.py)
- [big_vision/configs/common_fewshot.py](big_vision/configs/common_fewshot.py)
- [big_vision/configs/load_and_eval.py](big_vision/configs/load_and_eval.py)
- [big_vision/configs/transfer.py](big_vision/configs/transfer.py)
- [big_vision/configs/vit_i1k.py](big_vision/configs/vit_i1k.py)
- [big_vision/evaluators/fewshot_lsr.py](big_vision/evaluators/fewshot_lsr.py)
- [big_vision/input_pipeline.py](big_vision/input_pipeline.py)
- [big_vision/optax.py](big_vision/optax.py)
- [big_vision/pp/builder.py](big_vision/pp/builder.py)

</details>



This page documents the key training and evaluation workflows in the big_vision repository. It covers how to train models from scratch, perform transfer learning, evaluate models with different methodologies, and use dataset utilities. For information on specific model architectures, see [Models](#2.2), and for details on the preprocessing pipeline, see [Preprocessing Pipeline](#2.3).

## Overview of Workflows

Big Vision provides several standardized workflows for training and evaluating vision models at scale. These workflows are designed to be modular, configurable, and capable of handling large-scale experiments on TPU/GPU clusters.

**Standard Training Workflow Diagram**

```mermaid
flowchart TD
    subgraph Configuration
        Config["Configuration File"]
    end

    subgraph "Training Initialization"
        LoadConfig["Parse Config"]
        CreateMesh["Create Device Mesh"]
        InitDS["Initialize Dataset"]
        InitModel["Create Model"]
        InitOpt["Create Optimizer"]
    end

    subgraph "Training Loop"
        TrainStep["Training Step"]
        UpdateParams["Update Parameters"]
        Checkpoint["Checkpoint (Periodic)"]
        Evaluate["Evaluation (Periodic)"]
    end

    Config --> LoadConfig
    LoadConfig --> CreateMesh
    LoadConfig --> InitDS
    LoadConfig --> InitModel
    LoadConfig --> InitOpt
    
    InitDS --> TrainStep
    InitModel --> TrainStep
    InitOpt --> TrainStep
    
    TrainStep --> UpdateParams
    UpdateParams --> TrainStep
    UpdateParams --> Checkpoint
    UpdateParams --> Evaluate
    
    Evaluate --> TrainStep
```

Sources: [big_vision/train.py:432-496]()

## Standard Training Loop

The big_vision repository implements a flexible training loop system that allows for diverse model training workflows. The main components of the training loop are:

1. **Configuration loading and parsing**: The training loop starts by parsing a configuration file that defines parameters for the model, optimizer, data, and evaluation.

2. **Device mesh setup**: It creates a device mesh for efficient data-parallel or model-parallel training.

3. **Input pipeline initialization**: A dataset is created and data preprocessing is applied.

4. **Model and optimizer creation**: The model is initialized based on the configuration, and an optimizer is created.

5. **Training step definition**: The core training logic, including forward pass, loss calculation, gradient computation, and parameter updates.

6. **Checkpoint management**: Periodically saves model checkpoints for resuming training or evaluation.

7. **Evaluation**: Runs evaluations on validation sets at specified intervals.

**Training Loop Implementation**

The core training loop iterates through batches of data, performs update steps, and periodically runs evaluations:

```python
for step, batch in zip(range(first_step + 1, total_steps + 1), train_iter):
    # Update model parameters
    train_state, measurements = update_fn(train_state, rng_loop, batch)
    
    # Periodic logging
    if u.itstime(step, get_steps("log_training"), total_steps, host=0):
        # Measure and log metrics
        
    # Periodic checkpointing
    if u.itstime(step, get_steps("ckpt", None), total_steps, first=True):
        # Save checkpoint
        
    # Periodic evaluation
    for (name, evaluator, log_steps, prefix) in evaluators():
        if u.itstime(step, log_steps, total_steps, first=False, last=True):
            # Run evaluation
```

The main training file uses a series of initialization steps followed by the training loop:

1. **Environment Setup**: Sets up JAX and TensorFlow environment [big_vision/train.py:72-83]()
2. **Logging Initialization**: Configures logging and metrics writer [big_vision/train.py:89-123]()
3. **Device Mesh Creation**: Creates the computational mesh for distributed training [big_vision/train.py:134-142]()
4. **Data Pipeline**: Sets up the input pipeline and prefetching [big_vision/train.py:157-183]()
5. **Model & Optimizer**: Creates model and optimization strategy [big_vision/train.py:190-222]()
6. **Training State**: Initializes or loads training state [big_vision/train.py:322-369]()
7. **Evaluation Setup**: Configures evaluators [big_vision/train.py:376-410]()
8. **Training Loop**: Executes the main training loop [big_vision/train.py:432-496]()

Sources: [big_vision/train.py:1-518]()

## Transfer Learning Workflow

Transfer learning is a common workflow in computer vision where a pre-trained model is fine-tuned on a target dataset. Big Vision provides streamlined configurations and utilities for transfer learning.

**Transfer Learning Workflow Diagram**

```mermaid
flowchart TD
    subgraph "Model Selection"
        SelectModel["Select Pre-trained Model"]
        LoadModel["Load Pre-trained Weights"]
        ResetHead["Reset Classification Head"]
    end

    subgraph "Dataset Configuration"
        SelectDataset["Select Target Dataset"]
        ConfigPreprocessing["Configure Preprocessing"]
    end

    subgraph "Training Configuration"
        ConfigSchedule["Configure Learning Rate Schedule"]
        ConfigOptimizer["Configure Optimizer"]
        ConfigSteps["Set Training Steps"]
    end

    subgraph "Fine-tuning"
        Train["Fine-tune Model"]
        Evaluate["Evaluate Performance"]
    end

    SelectModel --> LoadModel
    LoadModel --> ResetHead
    
    SelectDataset --> ConfigPreprocessing
    
    ConfigSchedule --> Train
    ConfigOptimizer --> Train
    ConfigSteps --> Train
    ResetHead --> Train
    ConfigPreprocessing --> Train
    
    Train --> Evaluate
```

The transfer learning workflow in big_vision supports various pre-trained models and target datasets:

1. **Model selection**: Choose from pre-trained models such as ViT (Vision Transformer), BiT (Big Transfer), and MLP-Mixer.

2. **Dataset configuration**: Configure the target dataset, such as CIFAR-10, CIFAR-100, ImageNet, Oxford Pets, or Oxford Flowers.

3. **Preprocessing configuration**: Set up preprocessing operations appropriate for the target dataset, such as resizing, cropping, and data augmentation.

4. **Training configuration**: Configure learning rate, schedule, optimizer, and number of training steps.

The transfer learning configuration in [big_vision/configs/transfer.py]() provides functions for:

- Loading pre-trained models and resetting the classification head (`_set_model`)
- Configuring datasets and preprocessing (`_set_dataset`)
- Setting up task-specific configurations (`_set_task`)
- Configuring specialized evaluation for ImageNet variants (`_set_imagenet_variants`)

Key configuration options include:

- **Model initialization**: `config.model_init` specifies which pre-trained weights to load.
- **Head reset**: `config.model_load = dict(dont_load=['head/kernel', 'head/bias'])` ensures the classification head is reinitialized.
- **Learning rate scheduling**: Warm-up steps and cosine decay are configured for smooth fine-tuning.
- **Preprocessing**: Different crop strategies (inception_crop, resmall_crop, resize_crop) are available for different datasets.

Example command for transfer learning:
```
big_vision.train \
    --config big_vision/configs/transfer.py:model=vit-i21k-augreg-b/32,dataset=cifar10,crop=resmall_crop \
    --workdir gs://$GS_BUCKET_NAME/big_vision/workdir/`date '+%m-%d_%H%M'` --config.lr=0.03
```

Sources: [big_vision/configs/transfer.py:1-186]()

## Knowledge Distillation

Knowledge distillation is a technique where a smaller "student" model is trained to mimic the behavior of a larger "teacher" model. Big Vision supports knowledge distillation workflows by allowing the training loop to use teacher model predictions as soft targets.

The distillation workflow typically involves:

1. Loading a pre-trained teacher model
2. Creating a smaller student model
3. Using the teacher's predictions (logits) to guide the student's training
4. Combining this distillation loss with standard task loss

While there isn't a dedicated file for knowledge distillation in the provided sources, the training framework is flexible enough to implement distillation by modifying the loss function and using multiple models.

## Evaluation Workflows

Big Vision provides a comprehensive evaluation framework that supports various evaluation methodologies. Evaluations can be run both during training (periodically) and as standalone operations.

**Evaluation Workflow Diagram**

```mermaid
flowchart TD
    subgraph "Evaluation Configuration"
        ConfigEval["Define Evaluation Config"]
        SelectMetrics["Select Metrics"]
        SelectDataset["Select Evaluation Dataset"]
        ConfigPreprocessing["Configure Preprocessing"]
    end

    subgraph "Evaluation Setup"
        LoadModel["Load Model Checkpoint"]
        CreateEvaluator["Create Evaluator"]
        PrepareDataset["Prepare Evaluation Dataset"]
    end

    subgraph "Evaluation Loop"
        RunInference["Run Model Inference"]
        ComputeMetrics["Compute Metrics"]
        LogResults["Log Results"]
    end

    ConfigEval --> SelectMetrics
    ConfigEval --> SelectDataset
    ConfigEval --> ConfigPreprocessing
    
    LoadModel --> CreateEvaluator
    SelectMetrics --> CreateEvaluator
    PrepareDataset --> RunInference
    SelectDataset --> PrepareDataset
    ConfigPreprocessing --> PrepareDataset
    
    CreateEvaluator --> RunInference
    RunInference --> ComputeMetrics
    ComputeMetrics --> LogResults
```

Sources: [big_vision/evaluators/common.py:1-229](), [big_vision/configs/load_and_eval.py:1-144]()

### Standard Model Evaluation

Standard evaluation involves assessing a model's performance on a test dataset using metrics like accuracy, precision, recall, or F1 score.

The evaluator system in big_vision is designed to be modular and configurable:

1. **Evaluator Creation**: Evaluators are created from configuration and provided with prediction functions.
   ```python
   evaluators = eval_common.from_config(
       config, eval_fns,
       lambda s: write_note(f"Init evaluator: {s}…\n{u.chrono.note}"),
       lambda key, cfg: get_steps(key, default=None, cfg=cfg),
       devices_flat,
   )
   ```

2. **Evaluation Input Pipeline**: A custom input pipeline is created for evaluation with options for caching and prefetching.
   ```python
   def eval_input_pipeline(
       data, pp_fn, batch_size, devices, keep_on_cpu=(),
       cache="pipeline", prefetch=1, warmup=False,
   ):
   ```

3. **Evaluation Execution**: Evaluations are run on a model to produce metrics.
   ```python
   for key, value in evaluator.run(train_state):
       mw.measure(f"{prefix}{key}", value)
   ```

The `common.py` file provides utilities for:
- Creating evaluators from configuration
- Setting up evaluation input pipelines
- Handling distributed evaluation across multiple processes
- Saving evaluation results

Sources: [big_vision/evaluators/common.py:36-164]()

### Few-Shot Learning Evaluation

Few-shot learning evaluation assesses how well a model can generalize to new classes with only a few examples. Big Vision provides specialized configurations for few-shot evaluations.

**Few-Shot Evaluation Workflow**

```mermaid
flowchart TD
    subgraph "Few-Shot Configuration"
        ConfigShots["Configure Shot Counts (1,5,10,25)"]
        ConfigDatasets["Select Evaluation Datasets"]
        ConfigRegularization["Set L2 Regularization"]
        ConfigSeeds["Set Number of Seeds"]
    end

    subgraph "Few-Shot Evaluation"
        ExtractFeatures["Extract Features from Model"]
        TrainLinearClassifier["Train Linear Classifier on K Examples"]
        EvaluateClassifier["Evaluate Classifier Performance"]
        AggregateResults["Aggregate Results Across Seeds"]
    end

    ConfigShots --> TrainLinearClassifier
    ConfigDatasets --> ExtractFeatures
    ConfigRegularization --> TrainLinearClassifier
    ConfigSeeds --> AggregateResults
    
    ExtractFeatures --> TrainLinearClassifier
    TrainLinearClassifier --> EvaluateClassifier
    EvaluateClassifier --> AggregateResults
```

The few-shot learning evaluation in Big Vision:

1. Takes a pre-trained model and extracts features from the dataset using a specified representation layer (usually `pre_logits`).
2. For each specified shot count (e.g., 1, 5, 10, 25 examples per class), trains a linear classifier on these features.
3. Evaluates the performance of this classifier on test data.
4. Repeats the process with multiple seeds for statistical significance.

The `common_fewshot.py` file defines the configuration for few-shot learning:
- Shot counts: `config.setdefault('shots', (1, 5, 10, 25))`
- L2 regularization: `config.setdefault('l2_reg', 2.0 ** 10)`
- Number of seeds: `config.setdefault('num_seeds', 3)`
- Datasets: Caltech101, Cars196, CIFAR100, DTD, Oxford Pets, etc.
- Preprocessing pipeline: Resizing, cropping, and normalization

Sources: [big_vision/configs/common_fewshot.py:1-61]()

### Load and Evaluate Workflow

Big Vision supports loading pre-trained models and evaluating them without training, which is useful for benchmarking and analysis.

The `load_and_eval.py` config demonstrates this workflow:

1. **Model Loading**: Load a pre-trained model checkpoint.
   ```python
   config.model_name = 'vit'
   config.model_init = 'howto-i21k-B/32'
   config.model = dict(variant='B/32', pool_type='tok')
   ```

2. **Evaluation Configuration**: Configure evaluation datasets and metrics.
   ```python
   config.evals.test = get_eval('validation', 'original_label')
   config.evals.real = get_eval('validation', 'real_label')
   config.evals.v2 = get_eval('test', 'label', 'imagenet_v2')
   ```

3. **Making Training Loop Eval-Only**: Set parameters to turn the training loop into an evaluation-only run.
   ```python
   def eval_only(config, batch_size, spec_for_init):
     config.total_steps = 0
     config.input = {}
     config.input.batch_size = batch_size
     config.input.data = dict(name='bv:dummy', spec=spec_for_init)
     config.optax_name = 'identity'
     config.lr = 0.0
   ```

This workflow is particularly useful for evaluating pre-trained models on new datasets or with new metrics without requiring training resources.

Sources: [big_vision/configs/load_and_eval.py:1-144]()

## Dataset Utilities

Big Vision provides utilities for handling datasets in training and evaluation workflows.

### Preprocessing Operations

The preprocessing pipeline in Big Vision is built around composable operations registered in a central registry. These operations transform the input data before feeding it to the model.

**Key preprocessing operations include**:

- `value_range`: Transforms image values to a specified range
- `onehot`: One-hot encodes labels
- `keep`/`drop`: Filters keys in the data dictionary
- `copy`: Copies values between keys
- `choice`: Randomly samples elements from arrays
- `pad_to_shape`: Pads tensors to a specific shape
- `reshape`: Reshapes tensors

Example preprocessing pipeline string:
```
decode|resize_small(256)|central_crop(224)|value_range(-1, 1)|onehot(1000, key="label", key_result="labels")|keep("image", "labels")
```

These operations are composed in a pipeline specified as a string in the configuration, making it easy to define and modify data processing workflows.

Sources: [big_vision/pp/ops_general.py:1-469]()

### Dataset Configuration

Datasets are configured through a dictionary specifying the dataset name, split, and preprocessing. For example:

```python
config.input.data = dict(name='imagenet2012', split='train[:99%]')
config.input.pp = 'decode|inception_crop(384)|flip_lr|value_range(-1, 1)|onehot(1000, key="label", key_result="labels")|keep("image", "labels")'
```

For evaluation, datasets are configured similarly:
```python
config.evals.val = dict(
    type='classification',
    data=dict(name='imagenet2012', split='validation'),
    pp_fn='decode|resize_small(256)|central_crop(224)|value_range(-1, 1)|onehot(1000, key="label", key_result="labels")|keep("image", "labels")',
    loss_name='softmax_xent',
)
```

This configuration approach allows for flexibility in defining data sources and preprocessing for different phases of the model lifecycle.

Sources: [big_vision/configs/transfer.py:66-81](), [big_vision/configs/load_and_eval.py:105-113]()

## Summary

The training and evaluation workflows in Big Vision provide a comprehensive framework for developing, training, and evaluating vision models at scale. The modular design allows for easy customization while maintaining reproducibility across experiments.

Key components of these workflows include:
- Configurable training loop with periodic evaluation and checkpointing
- Transfer learning support for fine-tuning pre-trained models
- Comprehensive evaluation framework supporting standard, few-shot, and custom evaluations
- Flexible dataset utilities for preprocessing and configuration

These workflows enable researchers and practitioners to efficiently work with state-of-the-art vision models and contribute to advancing computer vision research.

---

