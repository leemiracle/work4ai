<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/simclr · page 4 Training Pipeline · fetched 2026-11-24 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [run.py](run.py)
- [tf2/run.py](tf2/run.py)

</details>



The SimCLR Training Pipeline manages the end-to-end process of model training, including data loading, model building, optimization, and evaluation. This document details the implementation and workflow of this critical system that supports both pretraining (self-supervised learning) and fine-tuning (supervised learning) modes. For information about the model architecture, see [Model Architecture](#2), and for details on the data pipeline, see [Data Pipeline](#3).

## Overview

The SimCLR training pipeline is implemented in both TensorFlow 1.x (`run.py`) and TensorFlow 2.x (`tf2/run.py`). Both implementations share the same high-level workflow but differ in their specific implementation details due to the differences between TensorFlow versions.

```mermaid
flowchart TD
    subgraph "SimCLR Training Pipeline"
        Config["build_input_fn\n(Data Configuration)"]
        ModelBuild["build_model_fn/Model\n(Model Creation)"]
        OptSetup["build_optimizer\n(Optimizer Setup)"]
        TrainLoop["train/train_multiple_steps\n(Training Loop)"]
        Eval["perform_evaluation\n(Evaluation)"]
        CkptSave["CheckpointManager\n(Model Saving)"]
    end
    
    Config --> TrainLoop
    ModelBuild --> TrainLoop
    OptSetup --> TrainLoop
    TrainLoop --> Eval
    TrainLoop --> CkptSave
    CkptSave --> ModelExport["build_hub_module/save\n(Model Export)"]
```

Sources: [run.py:363-447](), [tf2/run.py:466-664]()

## Training Modes

SimCLR supports two primary training modes, controlled by the `train_mode` flag:

### Pretraining Mode

In pretraining mode (`train_mode=pretrain`), the model learns representations through contrastive learning without using image labels:

1. The data pipeline generates two augmented views of each input image
2. Both views are processed through the model and projection head
3. The contrastive loss is calculated between positive pairs (different views of the same image) and negative pairs (views from different images)
4. The model is optimized to maximize agreement between positive pairs

### Fine-tuning Mode

In fine-tuning mode (`train_mode=finetune`), the model is adapted to a specific task using labeled data:

1. A pretrained model is loaded from a checkpoint
2. The model is modified to include a supervised head for classification
3. Specific layers can be frozen based on the `fine_tune_after_block` parameter
4. The model is trained using a standard supervised loss (cross-entropy)

```mermaid
flowchart LR
    subgraph "train_mode=pretrain"
        PretrainData["data.build_input_fn\n(Two Views)"]
        PretrainModel["model.build_model_fn\n(With Projection Head)"]
        PretrainLoss["objective.add_contrastive_loss\n(NT-Xent Loss)"]
        
        PretrainData --> PretrainModel
        PretrainModel --> PretrainLoss
    end
    
    subgraph "train_mode=finetune"
        FinetuneData["data.build_input_fn\n(Single View)"]
        FinetuneModel["model.build_model_fn\n(With Supervised Head)"]
        FinetuneLoss["objective.add_supervised_loss\n(Cross-Entropy Loss)"]
        
        FinetuneData --> FinetuneModel
        FinetuneModel --> FinetuneLoss
    end
    
    Checkpoint["checkpoint\n(Pretrained Weights)"] -.-> FinetuneModel
```

Sources: [run.py:113-115](), [tf2/run.py:106-108]()

## Training Loop Implementation

The training loop implementation differs between TensorFlow 1.x and 2.x versions:

### TensorFlow 1.x Implementation

The TF1 implementation uses the `TPUEstimator` API:

1. The dataset is created using `data_lib.build_input_fn()`
2. The model function is defined using `model_lib.build_model_fn()`
3. A `TPUEstimator` is initialized with the model function
4. Training is executed with `estimator.train()`
5. Evaluation is performed with `estimator.evaluate()`

### TensorFlow 2.x Implementation

The TF2 implementation uses a custom training loop with `tf.GradientTape()`:

1. A distribution strategy is created for TPU or GPU training
2. The dataset is created using `data_lib.build_distributed_dataset()`
3. The model and optimizer are defined within the strategy's scope
4. The training step function (`single_step()`) processes one batch at a time
5. The `train_multiple_steps()` function executes multiple training steps
6. Results are periodically checkpointed and evaluated

```mermaid
flowchart TD
    subgraph "TF1 Implementation (run.py)"
        TF1Data["data_lib.build_input_fn\n(Create Dataset)"]
        TF1Model["model_lib.build_model_fn\n(Define Model)"]
        TF1Estimator["tf_estimator.tpu.TPUEstimator\n(Initialize Estimator)"]
        TF1Train["estimator.train()\n(Execute Training)"]
        TF1Eval["perform_evaluation()\n(Evaluate Model)"]
        
        TF1Data --> TF1Train
        TF1Model --> TF1Estimator
        TF1Estimator --> TF1Train
        TF1Train --> TF1Eval
    end
    
    subgraph "TF2 Implementation (tf2/run.py)"
        TF2Strategy["tf.distribute.Strategy\n(Setup Distribution)"]
        TF2Data["data_lib.build_distributed_dataset()\n(Create Dataset)"]
        TF2Model["model_lib.Model\n(Create Model)"]
        TF2Optimizer["model_lib.build_optimizer()\n(Setup Optimizer)"]
        TF2Step["single_step()\n(Process Batch)"]
        TF2Multi["train_multiple_steps()\n(Execute Steps)"]
        TF2Checkpoint["checkpoint_manager.save()\n(Save Checkpoint)"]
        
        TF2Strategy --> TF2Model
        TF2Strategy --> TF2Data
        TF2Strategy --> TF2Optimizer
        TF2Data & TF2Model & TF2Optimizer --> TF2Step
        TF2Step --> TF2Multi
        TF2Multi --> TF2Checkpoint
    end
```

Sources: [run.py:414-445](), [tf2/run.py:557-662]()

## Optimization and Learning Rate Management

The SimCLR training pipeline offers several optimization strategies:

### Optimizer Selection

Three optimizer types are supported, controlled by the `optimizer` flag:

1. **LARS** (`optimizer=lars`): Default optimizer especially effective for large batch sizes
2. **Momentum** (`optimizer=momentum`): Traditional SGD with momentum
3. **Adam** (`optimizer=adam`): Adam optimizer

### Learning Rate Configuration

Learning rate is controlled by several parameters:

1. **Base Learning Rate** (`learning_rate`): Initial learning rate for batch size 256
2. **Learning Rate Scaling** (`learning_rate_scaling`): Method to scale learning rate with batch size
   - `linear`: LR = base_lr * (batch_size/256)
   - `sqrt`: LR = base_lr * sqrt(batch_size/256)
3. **Warmup** (`warmup_epochs`): Number of epochs to gradually increase learning rate
4. **Decay Schedule**: Cosine decay is applied after the warmup period

```mermaid
flowchart TD
    subgraph "Optimization System"
        OptType["FLAGS.optimizer\n(Optimizer Selection)"]
        LRBase["FLAGS.learning_rate\n(Base Learning Rate)"]
        LRScale["FLAGS.learning_rate_scaling\n(Scaling Method)"]
        Warmup["FLAGS.warmup_epochs\n(Warmup Period)"]
        
        OptType --> |"lars"| LARS["lars_optimizer.LARSOptimizer\n(LARS Implementation)"]
        OptType --> |"momentum"| SGD["tf.train.MomentumOptimizer\n(SGD Implementation)"]
        OptType --> |"adam"| Adam["tf.train.AdamOptimizer\n(Adam Implementation)"]
        
        LRBase & LRScale --> LRSchedule["model_lib.WarmUpAndCosineDecay\n(LR Schedule)"]
        Warmup --> LRSchedule
    end
```

Sources: [run.py:171-172](), [tf2/run.py:163-165](), [tf2/run.py:529-531]()

## Checkpoint Management and Model Export

The training pipeline includes robust mechanisms for saving and loading model states:

### Checkpoint Saving

Models are saved at regular intervals defined by `checkpoint_steps` or `checkpoint_epochs`:

- TF1: Using `tf_estimator.tpu.RunConfig` to configure checkpoint saving
- TF2: Using `tf.train.CheckpointManager` to manage checkpoints

### Model Export

Trained models can be exported in different formats for later use:

- TF1: Exports models as TF-Hub modules using `build_hub_module()`
- TF2: Exports models as SavedModel using `save()`

### Checkpoint Restoration

When resuming training or fine-tuning:

- TF1: Uses checkpoint provided via the `checkpoint` flag
- TF2: Uses `try_restore_from_checkpoint()` to restore from the latest checkpoint or a specified one

```mermaid
flowchart LR
    subgraph "Model Persistence"
        Training["Training Loop"]
        
        Training --> |"save_checkpoints_steps"| CkptSave["Checkpoint Saving"]
        Training --> |"train completion"| Export["Model Export"]
        
        CkptSave --> |"TF1"| TF1Hub["build_hub_module()\n(TF-Hub Module)"]
        CkptSave --> |"TF2"| TF2Saved["save()\n(SavedModel Format)"]
        
        Export --> |"TF1"| TF1Hub
        Export --> |"TF2"| TF2Saved
        
        Ckpt["Checkpoint File"] --> |"restore"| Resume["Resume Training"]
        Ckpt --> |"fine-tune"| Finetune["Fine-tune Model"]
    end
```

Sources: [run.py:248-306](), [run.py:308-360](), [tf2/run.py:287-306](), [tf2/run.py:308-337]()

## Evaluation System

The evaluation system measures model performance during and after training:

### Evaluation Methods

- **Regular Evaluation**: Evaluating the model at checkpoint intervals
- **Linear Evaluation During Pretraining** (TF2 only): Evaluating a linear classifier on top of the frozen model during pretraining
- **Final Evaluation**: Comprehensive evaluation after training completion

### Metrics Tracked

- **Pretraining**: Contrastive loss, contrastive accuracy, contrast entropy
- **Fine-tuning**: Supervised loss, top-1 and top-5 accuracy
- **General**: Total loss, weight decay/regularization loss

```mermaid
flowchart TD
    subgraph "Evaluation System"
        EvalData["data_lib.build_input_fn/build_distributed_dataset\n(Evaluation Dataset)"]
        EvalModel["Model with Frozen/Unfrozen Components"]
        
        EvalTF1["perform_evaluation()\n(TF1 Evaluation Function)"]
        EvalTF2["perform_evaluation()\n(TF2 Evaluation Function)"]
        
        MetricsTF1["Result Dictionary\n(TF1 Metrics)"]
        MetricsTF2["metrics.update_finetune_metrics_eval()\n(TF2 Metrics)"]
        
        EvalData --> EvalTF1
        EvalData --> EvalTF2
        EvalModel --> EvalTF1
        EvalModel --> EvalTF2
        
        EvalTF1 --> MetricsTF1
        EvalTF2 --> MetricsTF2
        
        MetricsTF1 --> ResultJSON["result.json\n(Results Storage)"]
        MetricsTF2 --> ResultJSON
    end
```

Sources: [run.py:308-360](), [tf2/run.py:348-432]()

## Usage Examples

Here are some examples of how to use the training pipeline:

### Pretraining on CIFAR-10

```
python run.py --train_mode=pretrain \
  --train_batch_size=512 --train_epochs=1000 \
  --learning_rate=1.0 --weight_decay=1e-4 --temperature=0.5 \
  --dataset=cifar10 --image_size=32 --eval_split=test --resnet_depth=18 \
  --use_blur=False --color_jitter_strength=0.5 \
  --model_dir=/tmp/simclr_test --use_tpu=False
```

### Pretraining on ImageNet with TPUs

```
python run.py --train_mode=pretrain \
  --train_batch_size=4096 --train_epochs=100 --temperature=0.1 \
  --learning_rate=0.075 --learning_rate_scaling=sqrt --weight_decay=1e-4 \
  --dataset=imagenet2012 --image_size=224 --eval_split=validation \
  --data_dir=$DATA_DIR --model_dir=$MODEL_DIR \
  --use_tpu=True --tpu_name=$TPU_NAME --train_summary_steps=0
```

### Fine-tuning on CIFAR-10

```
python run.py --mode=train_then_eval --train_mode=finetune \
  --fine_tune_after_block=4 --zero_init_logits_layer=True \
  --variable_schema='(?!global_step|(?:.*/|^)Momentum|head)' \
  --global_bn=False --optimizer=momentum --learning_rate=0.1 --weight_decay=0.0 \
  --train_epochs=100 --train_batch_size=512 --warmup_epochs=0 \
  --dataset=cifar10 --image_size=32 --eval_split=test --resnet_depth=18 \
  --checkpoint=/tmp/simclr_test --model_dir=/tmp/simclr_test_ft --use_tpu=False
```

Sources: [README.md:76-123](), [README.md:135-144](), [README.md:156-167]()

## Configuration Parameters

The training pipeline offers numerous configuration options controlled through command-line flags. The table below summarizes the most important parameters:

| Parameter | Description | Default | Example Values |
|-----------|-------------|---------|---------------|
| `train_mode` | Training mode: pretraining or fine-tuning | `pretrain` | `pretrain`, `finetune` |
| `train_batch_size` | Batch size for training | 512 | 256, 512, 4096 |
| `train_epochs` | Number of training epochs | 100 | 100, 1000 |
| `learning_rate` | Base learning rate | 0.3 | 0.1, 0.3, 1.0 |
| `learning_rate_scaling` | Method to scale learning rate | `linear` | `linear`, `sqrt` |
| `warmup_epochs` | Number of warmup epochs | 10 | 0, 10 |
| `weight_decay` | Weight decay coefficient | 1e-4 | 0, 1e-6, 1e-4 |
| `optimizer` | Optimizer type | `lars` | `lars`, `momentum`, `adam` |
| `temperature` | Temperature for contrastive loss | 0.1 | 0.1, 0.5 |
| `fine_tune_after_block` | Block after which to fine-tune | -1 | -1, 0, 4 |

Sources: [run.py:39-245](), [tf2/run.py:34-238]()

---

