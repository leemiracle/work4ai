<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/models · extra page Object Detection Training Pipeline · fetched 2026-11-19 -->

# Object Detection Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [research/object_detection/builders/dataset_builder.py](research/object_detection/builders/dataset_builder.py)
- [research/object_detection/builders/dataset_builder_test.py](research/object_detection/builders/dataset_builder_test.py)
- [research/object_detection/builders/decoder_builder.py](research/object_detection/builders/decoder_builder.py)
- [research/object_detection/builders/decoder_builder_test.py](research/object_detection/builders/decoder_builder_test.py)
- [research/object_detection/builders/input_reader_builder.py](research/object_detection/builders/input_reader_builder.py)
- [research/object_detection/builders/model_builder_tf1_test.py](research/object_detection/builders/model_builder_tf1_test.py)
- [research/object_detection/core/model.py](research/object_detection/core/model.py)
- [research/object_detection/core/standard_fields.py](research/object_detection/core/standard_fields.py)
- [research/object_detection/data_decoders/tf_example_decoder.py](research/object_detection/data_decoders/tf_example_decoder.py)
- [research/object_detection/data_decoders/tf_example_decoder_test.py](research/object_detection/data_decoders/tf_example_decoder_test.py)
- [research/object_detection/data_decoders/tf_sequence_example_decoder.py](research/object_detection/data_decoders/tf_sequence_example_decoder.py)
- [research/object_detection/data_decoders/tf_sequence_example_decoder_test.py](research/object_detection/data_decoders/tf_sequence_example_decoder_test.py)
- [research/object_detection/dataset_tools/download_and_preprocess_ava.sh](research/object_detection/dataset_tools/download_and_preprocess_ava.sh)
- [research/object_detection/dataset_tools/seq_example_util.py](research/object_detection/dataset_tools/seq_example_util.py)
- [research/object_detection/dataset_tools/seq_example_util_test.py](research/object_detection/dataset_tools/seq_example_util_test.py)
- [research/object_detection/export_tflite_ssd_graph_lib_tf1_test.py](research/object_detection/export_tflite_ssd_graph_lib_tf1_test.py)
- [research/object_detection/inputs.py](research/object_detection/inputs.py)
- [research/object_detection/inputs_test.py](research/object_detection/inputs_test.py)
- [research/object_detection/model_lib.py](research/object_detection/model_lib.py)
- [research/object_detection/model_lib_tf2_test.py](research/object_detection/model_lib_tf2_test.py)
- [research/object_detection/model_lib_v2.py](research/object_detection/model_lib_v2.py)
- [research/object_detection/model_main.py](research/object_detection/model_main.py)
- [research/object_detection/model_main_tf2.py](research/object_detection/model_main_tf2.py)
- [research/object_detection/model_tpu_main.py](research/object_detection/model_tpu_main.py)
- [research/object_detection/protos/input_reader.proto](research/object_detection/protos/input_reader.proto)
- [research/object_detection/utils/dataset_util.py](research/object_detection/utils/dataset_util.py)

</details>



This document describes the training infrastructure for object detection models in the Research Object Detection API. It covers the orchestration of training loops, input pipeline construction, model building, loss computation, and checkpoint management implemented in `model_lib_v2.py`.

For information about specific detection architectures like CenterNet, see [CenterNet Meta Architecture](#4.1.1). For the core Task/Trainer framework used in official models, see [Task and Trainer Architecture](#2.1).

## Overview

The Object Detection training pipeline provides a complete training system that:
- Parses pipeline configuration files to build models and input pipelines
- Supports TensorFlow 2.x eager execution with `tf.function` compilation
- Integrates with `tf.distribute.Strategy` for distributed training (TPU, multi-GPU, multi-worker)
- Manages checkpoints and fine-tuning from pre-trained models
- Provides both training and evaluation loops

The pipeline is designed for the Research Object Detection API and operates independently from the official models' Orbit framework.

**Main Training Loop Architecture**

```mermaid
graph TB
    ConfigFile["pipeline.config<br/>TrainEvalPipelineConfig"]
    
    ConfigFile --> ParseConfig["config_util.get_configs_from_pipeline_file()"]
    
    ParseConfig --> ModelConfig["model_config<br/>DetectionModel proto"]
    ParseConfig --> TrainConfig["train_config<br/>TrainConfig proto"]
    ParseConfig --> InputConfig["train_input_config<br/>InputReader proto"]
    
    subgraph "train_loop()"
        ModelConfig --> BuildModel["model_builder.build()<br/>Creates DetectionModel"]
        TrainConfig --> BuildOptimizer["optimizer_builder.build()"]
        InputConfig --> BuildDataset["inputs.train_input()<br/>Returns tf.data.Dataset"]
        
        BuildModel --> Model["detection_model<br/>Keras-based DetectionModel"]
        BuildOptimizer --> Optimizer["optimizer<br/>tf.keras.optimizers.Optimizer"]
        BuildDataset --> Dataset["train_input<br/>tf.data.Dataset"]
        
        Model --> TrainStep["eager_train_step()"]
        Optimizer --> TrainStep
        Dataset --> TrainStep
        
        TrainStep --> GradTape["tf.GradientTape<br/>Compute gradients"]
        GradTape --> ApplyGrad["optimizer.apply_gradients()"]
        
        ApplyGrad --> CheckpointMgr["tf.train.CheckpointManager<br/>Save checkpoints"]
        CheckpointMgr --> Summary["tf.summary<br/>TensorBoard logging"]
    end
    
    style ConfigFile fill:#f9f9f9
    style Model fill:#e8f5e9
    style Optimizer fill:#e8f5e9
    style Dataset fill:#e8f5e9
```

Sources: [research/object_detection/model_lib_v2.py:444-731]()

## Pipeline Configuration

Training is driven by a `TrainEvalPipelineConfig` protocol buffer that specifies all aspects of the training pipeline. The configuration is typically stored in a `.config` file and parsed at the start of training.

**Configuration Components**

| Component | Proto Type | Purpose |
|-----------|-----------|---------|
| `model` | `DetectionModel` | Defines model architecture (SSD, Faster R-CNN, CenterNet, etc.) |
| `train_config` | `TrainConfig` | Training hyperparameters, optimizer, fine-tuning settings |
| `train_input_config` | `InputReader` | Training data source, augmentation, batch size |
| `eval_config` | `EvalConfig` | Evaluation settings, metrics, visualization |
| `eval_input_configs` | `List[InputReader]` | Evaluation dataset configurations |

**Key Training Configuration Fields**

```mermaid
graph LR
    TrainConfig["train_config"]
    
    TrainConfig --> NumSteps["num_steps<br/>Total training steps"]
    TrainConfig --> Optimizer["optimizer<br/>Optimizer configuration"]
    TrainConfig --> FineTune["fine_tune_checkpoint<br/>Pre-trained checkpoint path"]
    TrainConfig --> FTType["fine_tune_checkpoint_type<br/>detection or classification"]
    TrainConfig --> Regularization["add_regularization_loss<br/>Include L2 regularization"]
    TrainConfig --> GradClip["gradient_clipping_by_norm<br/>Gradient clipping threshold"]
    TrainConfig --> UnpadGT["unpad_groundtruth_tensors<br/>Remove padding from GT"]
    TrainConfig --> BFloat16["use_bfloat16<br/>Use bfloat16 precision"]
```

The configuration is loaded and merged with command-line overrides using the `MODEL_BUILD_UTIL_MAP` dictionary, which provides factory functions for building components:

[research/object_detection/model_lib_v2.py:42-43](), [research/object_detection/model_lib_v2.py:497-512]()

Sources: [research/object_detection/model_lib_v2.py:444-543](), [research/object_detection/protos/train.proto]()

## Input Pipeline Construction

The input pipeline is constructed using the `inputs.train_input()` function, which builds a `tf.data.Dataset` that decodes TFRecords, applies preprocessing and augmentation, and batches examples.

**Input Pipeline Flow**

```mermaid
graph TB
    TFRecords["TFRecord files<br/>*.tfrecord"]
    
    TFRecords --> DatasetBuilder["dataset_builder.build()<br/>Read and shuffle files"]
    
    DatasetBuilder --> Decoder["tf_example_decoder.TfExampleDecoder<br/>Decode serialized examples"]
    
    Decoder --> TensorDict["tensor_dict<br/>InputDataFields"]
    
    TensorDict --> Transform["transform_input_data()<br/>Preprocessing pipeline"]
    
    subgraph "transform_input_data()"
        Transform --> DataAug["data_augmentation_fn<br/>Random crops, flips, etc."]
        DataAug --> ModelPreprocess["model.preprocess()<br/>Resize, normalize"]
        ModelPreprocess --> ImageResize["image_resizer_fn<br/>Resize to fixed shape"]
        ImageResize --> OneHot["One-hot encode classes"]
        OneHot --> Padding["pad_input_data_to_static_shapes()<br/>Pad to max_num_boxes"]
    end
    
    Padding --> Batch["dataset.batch()<br/>Create batches"]
    Batch --> Features["features dict<br/>image, hash_key, true_image_shape"]
    Batch --> Labels["labels dict<br/>groundtruth boxes, classes, masks, etc."]
    
    Features --> TrainStep
    Labels --> TrainStep
    
    style TensorDict fill:#fff4e1
    style Features fill:#e1f5ff
    style Labels fill:#e1f5ff
```

**Key InputDataFields**

The input pipeline produces dictionaries with standardized field names from `fields.InputDataFields`:

| Field | Type | Description |
|-------|------|-------------|
| `image` | `[batch, H, W, C]` | Preprocessed images |
| `true_image_shape` | `[batch, 3]` | True shapes before padding |
| `groundtruth_boxes` | `[batch, N, 4]` | Bounding boxes in [ymin, xmin, ymax, xmax] |
| `groundtruth_classes` | `[batch, N, num_classes]` | One-hot encoded classes |
| `groundtruth_weights` | `[batch, N]` | Per-box weights |
| `groundtruth_instance_masks` | `[batch, N, H, W]` | Optional instance masks |
| `groundtruth_keypoints` | `[batch, N, K, 2]` | Optional keypoints |
| `num_groundtruth_boxes` | `[batch]` | Valid boxes per image |

Sources: [research/object_detection/inputs.py:151-395](), [research/object_detection/inputs.py:398-590](), [research/object_detection/core/standard_fields.py:27-153]()

## Data Decoding and Preprocessing

### TFExample Decoding

The `TfExampleDecoder` class decodes serialized TFExamples into tensor dictionaries. It handles various optional features like instance masks, keypoints, and DensePose annotations.

**Decoder Configuration**

```mermaid
graph LR
    InputReader["InputReader proto"]
    
    InputReader --> LoadMasks["load_instance_masks<br/>PNG or numerical masks"]
    InputReader --> LoadKpts["num_keypoints<br/>Number of keypoints"]
    InputReader --> LoadDP["load_dense_pose<br/>DensePose annotations"]
    InputReader --> LoadMulticlass["load_multiclass_scores<br/>Soft labels"]
    InputReader --> LoadContext["load_context_features<br/>Context R-CNN features"]
    InputReader --> LabelMap["label_map_path<br/>String to int mapping"]
    
    LoadMasks --> Decoder
    LoadKpts --> Decoder
    LoadDP --> Decoder
    LoadMulticlass --> Decoder
    LoadContext --> Decoder
    LabelMap --> Decoder
    
    Decoder["TfExampleDecoder.__init__()"]
    
    Decoder --> KeysToFeatures["keys_to_features<br/>tf.FixedLenFeature specs"]
    Decoder --> ItemsToHandlers["items_to_handlers<br/>Decode handlers"]
```

Sources: [research/object_detection/data_decoders/tf_example_decoder.py:134-469](), [research/object_detection/protos/input_reader.proto:34-200]()

### Data Transformation Pipeline

The `transform_input_data()` function applies a series of transformations to prepare data for training:

1. **Data Augmentation** (optional): Random crops, flips, color distortions
2. **Model Preprocessing**: Normalize pixel values, apply model-specific transforms
3. **Image Resizing**: Resize to fixed dimensions for batching
4. **Class Encoding**: Convert class IDs to one-hot vectors
5. **Box Merging** (optional): Merge duplicate boxes with k-hot labels
6. **Padding**: Pad to `max_num_boxes` for static shapes

[research/object_detection/inputs.py:151-395]()

Sources: [research/object_detection/inputs.py:151-395]()

## Training Loop Orchestration

The `train_loop()` function is the main entry point that orchestrates the entire training process. It runs within a `tf.distribute.Strategy` scope to support distributed training.

**Training Loop Phases**

```mermaid
graph TB
    Start["train_loop() entry"]
    
    Start --> Phase1["Phase 1: Initialization"]
    
    subgraph "Phase 1: Initialization"
        Phase1 --> LoadConfig["Load pipeline config"]
        LoadConfig --> MergeOverrides["Merge external overrides"]
        MergeOverrides --> SaveConfig["Save final config to model_dir"]
    end
    
    SaveConfig --> Phase2["Phase 2: Build Components"]
    
    subgraph "Phase 2: Build Components"
        Phase2 --> BuildModel["Build detection_model<br/>MODEL_BUILD_UTIL_MAP"]
        BuildModel --> BuildDataset["Build train_input dataset"]
        BuildDataset --> BuildOpt["Build optimizer<br/>optimizer_builder.build()"]
        BuildOpt --> CreateVars["Create global_step variable"]
        CreateVars --> EnsureBuilt["_ensure_model_is_built()<br/>Dummy forward pass"]
    end
    
    EnsureBuilt --> Phase3["Phase 3: Checkpoint Loading"]
    
    subgraph "Phase 3: Checkpoint Loading"
        Phase3 --> CheckFineTune{"fine_tune_checkpoint<br/>specified?"}
        CheckFineTune -->|Yes| LoadFineTune["load_fine_tune_checkpoint()"]
        CheckFineTune -->|No| CreateCkpt["Create new Checkpoint object"]
        LoadFineTune --> RestoreLatest["Restore latest checkpoint"]
        CreateCkpt --> RestoreLatest
    end
    
    RestoreLatest --> Phase4["Phase 4: Training Loop"]
    
    subgraph "Phase 4: Training Loop"
        Phase4 --> Iterator["Create dataset iterator"]
        Iterator --> LoopStart{"global_step < train_steps?"}
        LoopStart -->|Yes| DistTrainStep["_dist_train_step()<br/>tf.function wrapped"]
        DistTrainStep --> RecordMetrics["Record summaries<br/>losses, learning_rate, steps_per_sec"]
        RecordMetrics --> CheckCkpt{"checkpoint_every_n<br/>steps elapsed?"}
        CheckCkpt -->|Yes| SaveCkpt["manager.save()"]
        CheckCkpt -->|No| LoopStart
        SaveCkpt --> LoopStart
        LoopStart -->|No| Cleanup["Clean temp directories"]
    end
    
    style Phase1 fill:#e8f5e9
    style Phase2 fill:#fff4e1
    style Phase3 fill:#e1f5ff
    style Phase4 fill:#f3e5f5
```

Sources: [research/object_detection/model_lib_v2.py:444-731]()

### Distribution Strategy Integration

The training loop automatically detects and uses the current `tf.distribute.Strategy`:

```mermaid
graph LR
    GetStrategy["tf.distribute.get_strategy()"]
    
    GetStrategy --> Check{"Strategy type?"}
    
    Check -->|"MirroredStrategy"| SyncReplicas["Synchronous training<br/>across GPUs"]
    Check -->|"TPUStrategy"| TPUTraining["TPU pod training<br/>with CrossShardOptimizer"]
    Check -->|"MultiWorkerMirroredStrategy"| MultiWorker["Multi-machine training<br/>with parameter server"]
    
    SyncReplicas --> StrategyRun["strategy.run()<br/>Replicate train_step"]
    TPUTraining --> StrategyRun
    MultiWorker --> StrategyRun
    
    StrategyRun --> ReduceOp["strategy.reduce()<br/>Sum losses across replicas"]
```

The strategy is used in two key places:
1. **Dataset distribution**: `strategy.experimental_distribute_datasets_from_function()` [research/object_detection/model_lib_v2.py:563-564]()
2. **Training step execution**: `strategy.run()` wraps `train_step_fn` [research/object_detection/model_lib_v2.py:650-656]()

Sources: [research/object_detection/model_lib_v2.py:545-564](), [research/object_detection/model_lib_v2.py:648-672]()

## Training Step Execution

The `eager_train_step()` function performs a single training iteration, computing losses and updating model weights.

**Training Step Data Flow**

```mermaid
graph TB
    Input["Features and Labels<br/>from dataset iterator"]
    
    Input --> Unstack["model_lib.unstack_batch()<br/>Unpad groundtruth tensors"]
    
    Unstack --> ProvideGT["model_lib.provide_groundtruth()<br/>Set model._groundtruth_lists"]
    
    ProvideGT --> GradTape["tf.GradientTape() context"]
    
    subgraph "Forward Pass"
        GradTape --> Predict["model.predict()<br/>preprocessed_images, true_image_shape"]
        Predict --> PredDict["prediction_dict<br/>Model-specific predictions"]
        PredDict --> Loss["model.loss()<br/>prediction_dict, true_image_shape"]
        Loss --> LossesDict["losses_dict<br/>Individual loss components"]
        LossesDict --> AddReg["Add regularization_losses()"]
        AddReg --> TotalLoss["total_loss<br/>Sum of all losses"]
    end
    
    TotalLoss --> ComputeGrad["tape.gradient()<br/>d(total_loss)/d(trainable_variables)"]
    
    ComputeGrad --> ClipGrad{"clip_gradients_value<br/>specified?"}
    ClipGrad -->|Yes| ClipByNorm["tf.clip_by_global_norm()"]
    ClipGrad -->|No| ApplyOpt
    ClipByNorm --> ApplyOpt["optimizer.apply_gradients()"]
    
    ApplyOpt --> IncrementStep["global_step.assign_add(1)"]
    
    IncrementStep --> Return["Return losses_dict"]
    
    style PredDict fill:#fff4e1
    style LossesDict fill:#e1f5ff
    style TotalLoss fill:#ffcdd2
```

**Loss Computation Details**

The `_compute_losses_and_predictions_dicts()` helper function orchestrates the forward pass:

1. **Provide Groundtruth**: `model_lib.provide_groundtruth()` extracts labels and calls `model.provide_groundtruth()` [research/object_detection/model_lib.py:326-429]()
2. **Predict**: `model.predict()` returns model-specific prediction tensors [research/object_detection/model_lib_v2.py:124-127]()
3. **Compute Losses**: `model.loss()` computes localization, classification, and auxiliary losses [research/object_detection/model_lib_v2.py:130-147]()
4. **Add Regularization**: Optional L2 regularization from `model.regularization_losses()` [research/object_detection/model_lib_v2.py:133-144]()

Sources: [research/object_detection/model_lib_v2.py:209-325](), [research/object_detection/model_lib_v2.py:54-149]()

### Batch Unstacking

The `unstack_batch()` function converts batched tensors into lists of per-image tensors and optionally removes padding:

```mermaid
graph LR
    BatchedTensors["Batched tensors<br/>[batch_size, num_boxes, ...]"]
    
    BatchedTensors --> Unstack["tf.unstack()<br/>Split batch dimension"]
    
    Unstack --> Lists["List of tensors<br/>One per image"]
    
    Lists --> Check{"unpad_groundtruth_tensors<br/>enabled?"}
    
    Check -->|Yes| NumGT["Get num_groundtruth_boxes"]
    NumGT --> Slice["tf.slice()<br/>Remove padding"]
    Slice --> UnpaddedLists["Unpadded lists"]
    
    Check -->|No| UnpaddedLists
```

This is necessary because groundtruth boxes are padded to `max_num_boxes` during batching, but the model expects unpadded lists.

Sources: [research/object_detection/model_lib.py:243-323]()

## Checkpoint Management

### Fine-Tuning from Pre-trained Models

The pipeline supports loading pre-trained checkpoints for transfer learning. The `load_fine_tune_checkpoint()` function handles two checkpoint types:

| Checkpoint Type | Description | Restore Strategy |
|-----------------|-------------|------------------|
| `detection` | Full detection model checkpoint | Restore all matching variables |
| `classification` | ImageNet pre-trained backbone | Restore only feature extractor variables |

**Checkpoint Loading Flow**

```mermaid
graph TB
    Config["train_config.fine_tune_checkpoint"]
    
    Config --> Validate["validate_tf_v2_checkpoint_restore_map()"]
    
    Validate --> EnsureBuilt{"run_model_on_dummy_input?"}
    
    EnsureBuilt -->|Yes| Dummy["_ensure_model_is_built()<br/>Run forward pass on dummy data"]
    EnsureBuilt -->|No| RestoreMap
    
    Dummy --> RestoreMap["model.restore_from_objects()<br/>fine_tune_checkpoint_type"]
    
    RestoreMap --> RestoreDict["restore_dict<br/>{'model': detection_model}"]
    
    RestoreDict --> CreateCkpt["tf.train.Checkpoint(**restore_dict)"]
    
    CreateCkpt --> Restore["checkpoint.restore(path)<br/>.expect_partial()"]
    
    Restore --> AssertMatch[".assert_existing_objects_matched()"]
```

The `restore_from_objects()` method returns a dictionary mapping checkpoint keys to model components. For detection checkpoints, it typically returns `{'model': self}`, restoring the entire model. For classification checkpoints, it may return only the feature extractor.

Sources: [research/object_detection/model_lib_v2.py:359-408](), [research/object_detection/model_lib_v2.py:152-187]()

### Training Checkpoint Management

During training, checkpoints are saved periodically using `tf.train.CheckpointManager`:

```mermaid
graph LR
    Components["global_step<br/>model<br/>optimizer"]
    
    Components --> CreateCkpt["tf.train.Checkpoint()<br/>step=global_step"]
    
    CreateCkpt --> Manager["tf.train.CheckpointManager()<br/>max_to_keep=7"]
    
    Manager --> Check{"Steps since last checkpoint<br/>>= checkpoint_every_n?"}
    
    Check -->|Yes| Save["manager.save()"]
    Save --> UpdateTime["Update checkpointed_step"]
    UpdateTime --> Check
    
    Check -->|No| Continue["Continue training"]
```

The `CheckpointManager` automatically handles:
- Keeping only the most recent N checkpoints (`checkpoint_max_to_keep`)
- Writing checkpoint metadata
- Cleaning up old checkpoints

Sources: [research/object_detection/model_lib_v2.py:611-714]()

### Multi-Worker Checkpoint Coordination

For distributed training with `MultiWorkerMirroredStrategy`, only the chief worker saves checkpoints. Non-chief workers use temporary directories:

[research/object_detection/model_lib_v2.py:411-442]()

Sources: [research/object_detection/model_lib_v2.py:411-442](), [research/object_detection/model_lib_v2.py:611-620]()

## Evaluation Pipeline

The `eager_eval_loop()` function evaluates a trained model on the evaluation dataset and computes detection metrics.

**Evaluation Flow**

```mermaid
graph TB
    EvalDataset["eval_dataset<br/>tf.data.Dataset"]
    
    EvalDataset --> Iterator["Create iterator"]
    
    Iterator --> Loop["Iterate over batches"]
    
    Loop --> Forward["Model forward pass"]
    
    subgraph "Per-Batch Processing"
        Forward --> Preprocess["model.preprocess()"]
        Preprocess --> Predict["model.predict()"]
        Predict --> Postprocess["model.postprocess()<br/>NMS, score thresholding"]
        Postprocess --> Detections["detections dict<br/>boxes, scores, classes, num_detections"]
        
        Forward --> PrepareGT["Prepare groundtruth"]
        PrepareGT --> GT["groundtruth dict"]
        
        Detections --> PrepareEval["prepare_eval_dict()<br/>Combine detections and GT"]
        GT --> PrepareEval
    end
    
    PrepareEval --> EvalDict["eval_dict<br/>Per-image evaluation data"]
    
    EvalDict --> Evaluators["Per-category evaluators<br/>COCO, Pascal VOC metrics"]
    
    Evaluators --> Aggregate["Aggregate metrics"]
    
    Aggregate --> Metrics["Detection metrics<br/>mAP, AR, etc."]
    
    Metrics --> Summary["Write to TensorBoard"]
```

**Evaluation Metrics**

The pipeline supports multiple evaluation protocols through the `eval_util` module:

| Evaluator | Metrics Computed |
|-----------|-----------------|
| `CocoDetectionEvaluator` | COCO-style mAP at IoU thresholds 0.5:0.95 |
| `PascalDetectionEvaluator` | Pascal VOC mAP at IoU 0.5 |
| `WeightedPascalDetectionEvaluator` | Weighted Pascal VOC metrics |
| `PrecisionAtRecallEvaluator` | Precision at specified recall levels |

Sources: [research/object_detection/model_lib_v2.py:833-1020](), [research/object_detection/model_lib_v2.py:733-823]()

### Continuous Evaluation

The `eval_continuously()` function monitors a checkpoint directory and evaluates new checkpoints as they appear:

```mermaid
graph TB
    Start["eval_continuously()"]
    
    Start --> Loop["Infinite loop"]
    
    Loop --> Latest["tf.train.latest_checkpoint()"]
    
    Latest --> Check{"New checkpoint?"}
    
    Check -->|No| Wait["time.sleep(wait_interval)"]
    Wait --> Timeout{"timeout exceeded?"}
    Timeout -->|Yes| Exit["Exit"]
    Timeout -->|No| Loop
    
    Check -->|Yes| LoadCkpt["Load checkpoint"]
    LoadCkpt --> EvalLoop["eager_eval_loop()"]
    EvalLoop --> LogMetrics["Log metrics to model_dir"]
    LogMetrics --> Loop
```

This is useful for monitoring training progress during long-running training jobs.

Sources: [research/object_detection/model_lib_v2.py:1023-1175]()

## Key Abstractions and Interfaces

### DetectionModel Abstract Interface

All detection models inherit from `model.DetectionModel`, which defines the contract for training and inference:

**DetectionModel Methods**

```mermaid
graph LR
    DetectionModel["model.DetectionModel<br/>Abstract base class"]
    
    DetectionModel --> Preprocess["preprocess(inputs)<br/>Resize and normalize"]
    DetectionModel --> Predict["predict(preprocessed_inputs)<br/>Forward pass"]
    DetectionModel --> Postprocess["postprocess(prediction_dict)<br/>NMS and filtering"]
    DetectionModel --> Loss["loss(prediction_dict)<br/>Compute training losses"]
    DetectionModel --> ProvideGT["provide_groundtruth(...)<br/>Store GT for loss computation"]
    DetectionModel --> RegLosses["regularization_losses()<br/>L2 weight decay"]
    DetectionModel --> RestoreMap["restore_map()<br/>Variable mapping for checkpoints"]
```

Concrete implementations include:
- `CenterNetMetaArch` [See page 4.1.1](#4.1.1)
- `SSDMetaArch`
- `FasterRCNNMetaArch`
- `MaskRCNNMetaArch`

Sources: [research/object_detection/core/model.py:76-303]()

### Input Pipeline Builder Functions

The `MODEL_BUILD_UTIL_MAP` dictionary provides factory functions used by the training loop:

| Function Key | Purpose | Returns |
|--------------|---------|---------|
| `get_configs_from_pipeline_file` | Parse config file | Config dictionary |
| `merge_external_params_with_configs` | Apply overrides | Updated configs |
| `create_pipeline_proto_from_configs` | Serialize config | Proto message |
| `detection_model_fn_base` | Build model | `DetectionModel` instance |

[research/object_detection/model_lib_v2.py:42-43](), [research/object_detection/model_lib.py:53-68]()

Sources: [research/object_detection/model_lib.py:53-68](), [research/object_detection/model_lib_v2.py:42-43]()

## Usage Examples

### Training from Command Line

The `model_main_tf2.py` script provides a command-line interface to `train_loop()`:

```bash
python model_main_tf2.py \
  --pipeline_config_path=path/to/pipeline.config \
  --model_dir=/tmp/model_outputs \
  --num_train_steps=10000 \
  --checkpoint_every_n=1000 \
  --use_tpu=False
```

[research/object_detection/model_main_tf2.py:1-115]()

### Evaluation Only Mode

To run evaluation on a trained model:

```bash
python model_main_tf2.py \
  --pipeline_config_path=path/to/pipeline.config \
  --model_dir=/tmp/eval_outputs \
  --checkpoint_dir=/tmp/trained_model \
  --eval_timeout=3600
```

When `checkpoint_dir` is specified, the script runs `eval_continuously()` instead of training.

Sources: [research/object_detection/model_main_tf2.py:75-112]()

### TPU Training

For TPU training, use the TPUStrategy:

```python
resolver = tf.distribute.cluster_resolver.TPUClusterResolver(tpu_name)
tf.config.experimental_connect_to_cluster(resolver)
tf.tpu.experimental.initialize_tpu_system(resolver)
strategy = tf.distribute.experimental.TPUStrategy(resolver)

with strategy.scope():
    model_lib_v2.train_loop(
        pipeline_config_path=config_path,
        model_dir=model_dir,
        train_steps=train_steps,
        use_tpu=True
    )
```

[research/object_detection/model_main_tf2.py:91-111]()

Sources: [research/object_detection/model_main_tf2.py:91-111]()

---

