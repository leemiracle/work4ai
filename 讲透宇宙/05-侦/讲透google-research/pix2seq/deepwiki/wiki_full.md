# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the Pix2Seq repository, a comprehensive framework for transforming computer vision tasks into sequence generation problems. The codebase implements a unified approach to handle various vision tasks through generative modeling techniques, supporting both autoregressive and diffusion models.

## Purpose of Pix2Seq

Pix2Seq converts traditional computer vision tasks into sequence generation problems, providing a language-like interface for visual understanding. This approach enables a single architecture to handle multiple tasks such as object detection, instance segmentation, keypoint detection, and image captioning by generating appropriate sequences for each task.

The system treats vision tasks as sequence-to-sequence problems, where:
- Input: An image processed through an encoder to extract features
- Output: A sequence of tokens representing task-specific information (coordinates, classes, mask points, etc.)

For more detailed information about the key concepts behind Pix2Seq, see [Key Concepts](#1.1).

Sources: [README.md:3-4]()

## System Overview

Pix2Seq employs an encoder-decoder architecture that processes images and generates sequences:

```mermaid
flowchart LR
    subgraph "Pix2Seq Core Architecture"
        Image["Input Image"] --> Encoder["Image Encoder\n(ViT/ResNet/FIT)"]
        Encoder --> Features["Image Features"]
        Features --> Decoder["Sequence Decoder\n(Autoregressive/Diffusion)"]
        Decoder --> Sequence["Output Sequence"]
        Sequence --> TaskSpecific["Task-Specific\nPostprocessing"]
    end
```

The main components include:

1. **Image Encoder**: Extracts visual features from input images
   - Supports multiple architectures: Vision Transformer (ViT), ResNet, and Feature Interaction Transformer (FIT)

2. **Sequence Decoder**: Generates task-specific sequences
   - **Autoregressive Decoder**: Generates one token at a time, conditioned on previous tokens
   - **Diffusion Decoder**: Uses diffusion models for sequence generation

3. **Task-Specific Processing**: Interprets the generated sequences according to the task (detection, segmentation, etc.)

Sources: [README.md:3-4](), [README.md:13-19]()

## Task Support

Pix2Seq supports multiple computer vision tasks through a unified sequence generation interface:

```mermaid
flowchart TD
    subgraph "Task Implementations in Pix2Seq"
        TaskInterface["Sequence Interface"]
        
        TaskInterface --> ObjDet["Object Detection\n(tasks/object_detection.py)"]
        TaskInterface --> InstSeg["Instance Segmentation\n(tasks/instance_segmentation.py)"]
        TaskInterface --> Keypoint["Keypoint Detection\n(tasks/keypoint_detection.py)"]
        TaskInterface --> Caption["Image Captioning\n(tasks/captioning.py)"]
        TaskInterface --> PanopticDiff["Panoptic Diffusion\n(tasks/panoptic_diffusion.py)"]
        
        ObjDet -->|"[x1, y1, x2, y2, class]"| Boxes["Bounding Boxes"]
        InstSeg -->|"[x1, y1, x2, y2, mask_points]"| Masks["Instance Masks"]
        Keypoint -->|"[x1, y1, x2, y2, keypoints]"| Points["Keypoint Coordinates"]
        Caption -->|"[text_tokens]"| Text["Text Description"]
        PanopticDiff -->|"Diffusion Process"| PanopticSeg["Panoptic Segmentation"]
    end
```

Each task converts its specific visual elements into a sequence format:

1. **Object Detection**: Generates sequences of bounding box coordinates and class labels
2. **Instance Segmentation**: Generates bounding boxes with additional mask point coordinates
3. **Keypoint Detection**: Generates bounding boxes with keypoint coordinates
4. **Image Captioning**: Generates text tokens describing the image content
5. **Panoptic Diffusion**: Uses diffusion models for panoptic segmentation

Sources: [README.md:53-58](), [README.md:118-164]()

## Model Architecture

The Pix2Seq codebase implements several model architectures for both encoding and decoding:

```mermaid
classDiagram
    class Model {
        +__init__(config)
        +call(images, seq, training)
        +infer(images, prompt_seq, encoded)
    }
    
    class EncoderTypes {
        VisionTransformer
        ResNetTransformer
        FITEncoder
    }
    
    class DecoderTypes {
        AutoregressiveDecoder
        DiffusionDecoder
    }
    
    class TransformerEncoder {
        +__init__(config)
        +call(x, mask, training, ret_list)
    }
    
    class VisionTransformer {
        +__init__(config)
        +call(x, training)
    }
    
    class ResNetTransformer {
        +__init__(config)
        +call(x, training)
    }
    
    class AutoregressiveDecoder {
        +__init__(config)
        +call(tokens, encoded, training)
        +infer(prompt, encoded, max_seq_len)
    }
    
    class FIT {
        +__init__(config)
        +call(x, y, training)
    }
    
    class Task {
        +__init__(config)
        +preprocess_single(dataset, batch_duplicates, training)
        +preprocess_batched(batched_examples, training)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(batched_examples, pred_seq, logits)
        +postprocess_cpu(outputs)
    }
    
    Model --> EncoderTypes : uses
    Model --> DecoderTypes : uses
    
    EncoderTypes --> VisionTransformer : includes
    EncoderTypes --> ResNetTransformer : includes
    EncoderTypes --> FIT : includes
    
    DecoderTypes --> AutoregressiveDecoder : includes
    DecoderTypes --> FIT : includes
    
    Task --> Model : uses
```

Key architectural components:

1. **Encoders**:
   - **Vision Transformer (ViT)**: Processes images as sequences of patches
   - **ResNet Transformer**: Uses ResNet backbone with transformer layers
   - **FIT (Feature Interaction Transformer)**: A novel architecture with far-reaching interleaved transformers

2. **Decoders**:
   - **Autoregressive Decoder**: Generates sequences token by token
   - **Diffusion Decoder**: Uses diffusion models for sequence generation

3. **Tasks**: Each task implementation handles preprocessing, inference, and postprocessing for its specific requirements

Sources: [README.md:13-15](), [README.md:18-19](), [README.md:23-51]()

## Configuration System

Pix2Seq uses a flexible configuration system to specify model architectures, tasks, datasets, and training parameters:

```mermaid
flowchart TD
    subgraph "Configuration System"
        Config["Config"]
        Config --> ModelConfig["model: dict"]
        Config --> DatasetConfig["dataset: dict"]
        Config --> TaskConfig["task: dict"]
        Config --> OptimizationConfig["optimization: dict"]
        Config --> TrainConfig["train: dict"]
        Config --> EvalConfig["eval: dict"]
        
        ModelConfig --> EncoderType["encoder_name\n(vit, resnet, fit)"]
        ModelConfig --> EncoderVariant["encoder_variant\n(B/L for ViT, etc.)"]
        ModelConfig --> ImageSize["image_size"]
        ModelConfig --> MaxSeqLen["max_seq_len"]
        ModelConfig --> PretrainedCkpt["pretrained_ckpt"]
        
        TaskConfig --> TaskName["task_name\n(object_detection, etc.)"]
        TaskConfig --> TaskParams["task-specific parameters"]
        
        DatasetConfig --> DatasetName["dataset_name"]
        DatasetConfig --> DatasetParams["dataset parameters"]
    end
```

The configuration system supports:

1. **Model configuration**: Specifies encoder type, image size, sequence length, etc.
2. **Task configuration**: Defines the task type and its specific parameters
3. **Dataset configuration**: Specifies the dataset and its parameters
4. **Training configuration**: Defines batch size, epochs, etc.
5. **Evaluation configuration**: Specifies evaluation parameters and metrics

Key configuration files include:
- `config_det_finetune.py`: For object detection fine-tuning
- `config_multi_task.py`: For multi-task training and evaluation
- `config_diffusion_*.py`: For diffusion models

Sources: [README.md:92-99](), [README.md:109-110](), [README.md:118-122]()

## Available Models and Checkpoints

Pix2Seq provides several pretrained checkpoints for various tasks:

| Task Type | Backbone Options | Image Sizes | Available In |
|-----------|------------------|-------------|--------------|
| Object Detection | ResNet-50, ResNet-50 (C4), ViT-B, ViT-L | 640×640, 1024×1024, 1333×1333 | Cloud Storage |
| Multi-task Models | ViT-B | 640×640, 1024×1024 | Cloud Storage |

These pretrained models can be used for inference or fine-tuning on custom datasets.

Sources: [README.md:26-59]()

## Extension Components

The Pix2Seq repository includes several extensions beyond the core functionality:

1. **FitTransformer (FIT)**: A novel architecture with far-reaching interleaved transformers that can be used as an encoder, diffusion decoder, or autoregressive decoder

2. **Diffusion Models**:
   - **Bit Diffusion**: For generating discrete data
   - **RIN (Recursive Iterative Network)**: For scalable adaptive computation
   - **Panoptic Diffusion**: For panoptic segmentation tasks

For more detailed information about these extensions, see [FIT Architecture](#3.1.2) and [Diffusion Models](#5).

Sources: [README.md:13-21](), [README.md:202-244]()

The Pix2Seq repository offers a flexible and unified approach to computer vision tasks through sequence generation, supporting multiple architectures and tasks within a consistent framework.

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/ar_model.py](models/ar_model.py)

</details>



This document explains the fundamental concepts behind Pix2Seq, a framework that transforms computer vision tasks into sequence generation problems. It covers the core architectural components and the sequence-based approach that allows Pix2Seq to handle diverse vision tasks with a unified interface. For information about the overall system architecture, see [System Architecture](#1.2).

## Sequence-based Approach to Vision Tasks

Pix2Seq introduces a novel paradigm: instead of having specialized architectures for different computer vision tasks, it reformulates these tasks as sequence generation problems. This approach allows diverse vision tasks to be handled by a single architectural framework.

```mermaid
flowchart LR
    subgraph "Input" 
        Image["Input Image"]
    end
    
    subgraph "Conventional Computer Vision" 
        Image --> ObjDetNetwork["Object Detection Network"]
        Image --> SegNetwork["Segmentation Network"]
        Image --> KeypointNetwork["Keypoint Network"]
        Image --> CaptionNetwork["Captioning Network"]
        
        ObjDetNetwork --> BoxOutput["Bounding Boxes"]
        SegNetwork --> MaskOutput["Segmentation Masks"]
        KeypointNetwork --> PointOutput["Keypoints"]
        CaptionNetwork --> TextOutput["Text Captions"]
    end
    
    subgraph "Pix2Seq Approach"
        Image2["Input Image"] --> Encoder["Image Encoder"]
        Encoder --> Decoder["Autoregressive Decoder"]
        
        Decoder --> Seq1["Object Detection Sequence\n(x1,y1,x2,y2,class)"]
        Decoder --> Seq2["Segmentation Sequence\n(x1,y1,x2,y2,mask points)"]
        Decoder --> Seq3["Keypoint Sequence\n(x1,y1,x2,y2,keypoints)"]
        Decoder --> Seq4["Caption Sequence\n(text tokens)"]
    end
```

Sources: [README.md:1-11](), [models/ar_model.py:16-17]()

## Encoder-Decoder Architecture

At the heart of Pix2Seq is an encoder-decoder architecture that processes images and generates output sequences.

```mermaid
flowchart TD
    subgraph "Encoder-Decoder Model"
        Images["Input Images"] --> Encoder["Image Encoder\n(VisionTransformer, ResNetTransformer, or FIT)"]
        Encoder --> Features["Image Features"]
        Features --> Decoder["Autoregressive Decoder"]
        Prompt["Optional Prompt Sequence"] --> Decoder
        Decoder --> OutputSequence["Output Token Sequence"]
    end
    
    subgraph "Model Implementation"
        Model["Model Class"] --> EncodeFn["_encode_images()"]
        Model --> CallFn["call()"]
        Model --> InferFn["infer()"]
        
        EncodeFn --> TileVis["_tile_vis_output()"]
        CallFn --> EncodeFn
        CallFn --> DecoderCall["decoder()"]
        InferFn --> EncodeFn
        InferFn --> DecoderInfer["decoder.infer()"]
    end
```

Sources: [models/ar_model.py:32-176]()

### Encoder Components

Pix2Seq supports three types of encoders:

1. **Vision Transformer (ViT)**: A transformer-based architecture that processes images as sequences of patches
2. **ResNet Transformer (ResT)**: A CNN-based architecture that extracts features using ResNet blocks and transforms them
3. **Feature Interaction Transformer (FIT)**: A novel architecture that processes images as multiple glimpses with feature interactions

The encoder converts the input image into a set of feature vectors that the decoder can attend to.

Sources: [models/ar_model.py:42-58](), [README.md:13-15]()

### Decoder Components

The core decoder in Pix2Seq is an **Autoregressive Decoder** that predicts tokens one at a time, conditioned on previously generated tokens and image features. During inference, the decoder can:

- Accept prompt sequences to guide generation
- Use temperature-controlled sampling
- Apply top-k and top-p filtering to control generation diversity

Sources: [models/ar_model.py:73-78](), [models/ar_model.py:135-176]()

## Sequence Representation of Vision Tasks

Pix2Seq transforms various vision tasks into token sequences through a unified vocabulary. This table shows how different tasks are represented:

| Task | Sequence Representation | Example |
|------|-------------------------|---------|
| Object Detection | `[x1, y1, x2, y2, class]` per object | `[0.1, 0.2, 0.3, 0.4, "person"]` |
| Instance Segmentation | `[x1, y1, x2, y2, px1, py1, px2, py2, ...]` | `[0.1, 0.2, 0.3, 0.4, 0.15, 0.22, ...]` |
| Keypoint Detection | `[x1, y1, x2, y2, kx1, ky1, kx2, ky2, ...]` | `[0.1, 0.2, 0.3, 0.4, 0.15, 0.25, ...]` |
| Image Captioning | `[token1, token2, token3, ...]` | `["a", "cat", "sitting", "on", "a", "mat"]` |

The uniform sequence interface allows the model to handle multiple tasks using the same architecture, with only task-specific processing for the final outputs.

Sources: [README.md:52-55]()

```mermaid
flowchart LR
    subgraph "Unified Sequence Approach"
        Image["Input Image"] --> Tokens["Token Sequence"]
        
        subgraph "Token Vocabulary"
            Coordinates["Coordinate Tokens\n(quantized x,y values)"]
            Classes["Class Tokens\n(object categories)"]
            TextVocab["Text Vocabulary\n(for captioning)"]
            Special["Special Tokens\n(separators, etc.)"]
        end
        
        Tokens --> TokenProcess["Task-specific\nProcessing"]
        TokenProcess --> ObjDet["Object Detection\nOutput"]
        TokenProcess --> InstSeg["Instance Segmentation\nOutput"]
        TokenProcess --> Keypoint["Keypoint Detection\nOutput"]
        TokenProcess --> Caption["Caption\nOutput"]
    end
```

Sources: [README.md:3-4]()

## Training and Inference

### Training Process

During training, the model processes images and generates logits for each token in the target sequence:

1. The encoder extracts image features
2. The decoder predicts the next token based on previous tokens and image features
3. The loss is calculated based on the predicted tokens versus ground truth tokens

The token weights are applied to focus on non-padding tokens during loss calculation, improving training efficiency.

Sources: [models/ar_model.py:117-133](), [models/ar_model.py:199-224]()

### Inference Process

During inference, the model generates sequences autoregressively:

1. The encoder extracts image features
2. The decoder starts with a prompt sequence (which may be empty)
3. The model generates tokens one by one, with each new token conditioned on previously generated tokens
4. The process continues until a maximum sequence length is reached or an end token is generated

The model supports various sampling strategies including temperature scaling, top-k, and top-p filtering.

Sources: [models/ar_model.py:135-176]()

## Model Architecture Implementation

The `Model` class in Pix2Seq implements the encoder-decoder architecture with the following key methods:

- `__init__`: Creates the encoder, projection layers, and decoder
- `_encode_images`: Processes images through the encoder and prepares features for the decoder
- `call`: Forward pass for training, generating logits for each token
- `infer`: Generates token sequences for inference

```mermaid
classDiagram
    class Model {
        +encoder: VisionTransformer|ResNetTransformer|FIT
        +decoder: AutoregressiveDecoder
        +proj: Dense
        +proj_ln: LayerNormalization
        +_encode_images(images, training)
        +_tile_vis_output(vis_output, seq)
        +call(images, seq, training)
        +infer(images, prompt_seq, encoded, parameters)
    }
    
    class ARTrainer {
        +compute_loss(preprocess_outputs)
    }
    
    Model <-- ARTrainer: uses
```

Sources: [models/ar_model.py:32-176](), [models/ar_model.py:179-224]()

## Key Benefits of the Pix2Seq Approach

1. **Unified Architecture**: A single model architecture can handle multiple vision tasks
2. **Sequential Formulation**: Transforming vision tasks into sequence generation leverages advances in language modeling
3. **Flexibility**: The approach can be extended to new tasks by defining appropriate sequence representations
4. **Multi-task Learning**: The model can be trained on multiple tasks simultaneously, sharing knowledge across tasks

Sources: [README.md:3-4](), [README.md:52-55]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/ar_model.py](models/ar_model.py)
- [run.py](run.py)

</details>



This document provides a high-level overview of the Pix2Seq system architecture. It explains the core components of the system, their relationships, and how they work together to enable the transformation of computer vision tasks into sequence generation problems. 

For a conceptual understanding of the approach, see [Key Concepts](#1.1). For implementation details of specific architectural components, refer to [Model Architecture](#3.1).

## Overview

Pix2Seq is built around a unified architecture that frames computer vision tasks as sequence prediction problems. At a high level, the system consists of an image encoder that extracts features from input images and an autoregressive decoder that generates output sequences representing various types of predictions (e.g., bounding boxes, segmentation masks, keypoints, or captions).

```mermaid
flowchart TD
    subgraph CoreArchitecture["Pix2Seq Core Architecture"]
        Images["Input Images"] --> Encoder["Image Encoder"]
        Encoder --> ImageFeatures["Image Features"]
        ImageFeatures --> Decoder["Autoregressive Decoder"]
        PromptTokens["Prompt Tokens"] --> Decoder
        Decoder --> OutputSequence["Output Sequence"]
        OutputSequence --> TaskPostprocessing["Task-Specific Postprocessing"]
        TaskPostprocessing --> Predictions["Predictions"]
    end
```

Sources: [README.md:1-20](), [models/ar_model.py:16-34]()

## System Components

The Pix2Seq framework is organized into several key components that interact with each other:

```mermaid
classDiagram
    class Model {
        +__init__(config)
        +call(images, seq, training)
        +infer(images, prompt_seq, encoded)
    }
    
    class Task {
        +preprocess_single(dataset)
        +preprocess_batched(examples, training)
        +infer(model, inputs)
        +postprocess_tpu(outputs)
        +postprocess_cpu(outputs)
        +evaluate(results)
    }
    
    class Dataset {
        +pipeline(process_single_example, batch_size)
        +__init__(config)
    }
    
    class Trainer {
        +train_step(examples, tasks, strategy)
        +compute_loss(preprocessed_outputs)
    }
    
    class Configuration {
        +model
        +task
        +dataset
        +train
        +eval
        +optimization
    }
    
    Model --> Configuration : uses
    Task --> Configuration : uses
    Dataset --> Configuration : uses
    Trainer --> Model : uses
    Task --> Model : uses model for inference
    Task --> Dataset : processes dataset examples
    Trainer --> Task : processes task outputs
```

Sources: [run.py:76-135](), [models/ar_model.py:32-176]()

### Model Components

The model architecture consists of two main components: an encoder for processing images and an autoregressive decoder for generating sequence outputs.

```mermaid
flowchart LR
    subgraph Encoders["Image Encoders"]
        VIT["VisionTransformer"]
        REST["ResNetTransformer"]
        FIT["Feature Interaction Transformer"]
    end
    
    subgraph Decoder["Autoregressive Decoder"]
        TOKEN["Token Embedding"]
        TRANS["Transformer Layers"]
        OUT["Output Layer"]
    end
    
    subgraph Projection["Encoder-Decoder Connection"]
        PROJ["Projection Layer"]
        POS["Positional Embedding"]
    end
    
    Images["Input Images"] --> Encoders
    Encoders --> EncodedFeatures["Encoded Features"]
    EncodedFeatures --> Projection
    Projection --> DecoderCompatibleFeatures["Projected Features"]
    DecoderCompatibleFeatures --> Decoder
    PromptSeq["Prompt Sequence"] --> Decoder
    Decoder --> OutputSeq["Output Sequence"]
```

Sources: [models/ar_model.py:35-116](), [models/ar_model.py:227-286]()

#### Encoder Options

Pix2Seq supports multiple encoder architectures that can be selected through configuration:

1. **Vision Transformer (ViT)**: Processes images as a sequence of patches using a standard Transformer architecture.
2. **ResNet Transformer (REST)**: Uses a ResNet backbone followed by transformer layers.
3. **Feature Interaction Transformer (FIT)**: A more advanced transformer architecture that processes hierarchical glimpses of the image.

The encoder choice significantly impacts model parameters and performance:

| Encoder      | Parameters | Description |
|--------------|------------|-------------|
| ResNet-50    | 36.6M      | Standard ResNet backbone with transformer layers |
| ResNet-50 C4 | 84.7M      | ResNet with C4 feature extraction |
| ViT-B        | 115.2M     | Standard Vision Transformer (base size) |
| ViT-L        | 341.2M     | Larger Vision Transformer |
| FIT          | Varies     | Feature Interaction Transformer with configurable parameters |

Sources: [README.md:23-58](), [models/ar_model.py:44-58](), [models/ar_model.py:237-252]()

#### Autoregressive Decoder

The autoregressive decoder is a transformer-based sequence generator that produces output tokens one at a time, conditioning each new token on all previously generated tokens and the encoded image features:

```mermaid
flowchart TD
    EncFeatures["Encoded Image Features"] --> CrossAttention["Cross-Attention"]
    PrevTokens["Previously Generated Tokens"] --> SelfAttention["Self-Attention"]
    SelfAttention --> CrossAttention
    CrossAttention --> FFN["Feed-Forward Network"]
    FFN --> OutProj["Output Projection"]
    OutProj --> TokenProbs["Token Probabilities"]
    TokenProbs --> Sampling["Token Sampling"]
    Sampling --> NextToken["Next Token"]
    NextToken --> UpdatePrevTokens["Update Previous Tokens"]
    UpdatePrevTokens -- "Next iteration" --> SelfAttention
```

Sources: [models/ar_model.py:73-78](), [models/ar_model.py:172-176]()

### Task System

Pix2Seq uses a task system to handle different computer vision problems through the same sequence generation interface:

```mermaid
classDiagram
    class TaskRegistry {
        +register(task_name)
        +lookup(task_name)
    }
    
    class Task {
        <<interface>>
        +preprocess_single(dataset)
        +preprocess_batched(examples, training)
        +infer(model, inputs)
        +postprocess_tpu(outputs)
        +postprocess_cpu(outputs)
        +evaluate(results)
    }
    
    class ObjectDetection {
        +preprocess_single(dataset)
        +preprocess_batched(examples, training)
        +infer(model, inputs)
        +postprocess_tpu(outputs)
        +postprocess_cpu(outputs)
        +evaluate(results)
    }
    
    class InstanceSegmentation {
        +preprocess_single(dataset)
        +preprocess_batched(examples, training)
        +infer(model, inputs)
        +postprocess_tpu(outputs)
        +postprocess_cpu(outputs)
        +evaluate(results)
    }
    
    class KeypointDetection {
        +preprocess_single(dataset)
        +preprocess_batched(examples, training)
        +infer(model, inputs)
        +postprocess_tpu(outputs)
        +postprocess_cpu(outputs)
        +evaluate(results)
    }
    
    class Captioning {
        +preprocess_single(dataset)
        +preprocess_batched(examples, training)
        +infer(model, inputs)
        +postprocess_tpu(outputs)
        +postprocess_cpu(outputs)
        +evaluate(results)
    }
    
    TaskRegistry --> Task : registers/returns
    Task <|-- ObjectDetection : implements
    Task <|-- InstanceSegmentation : implements
    Task <|-- KeypointDetection : implements
    Task <|-- Captioning : implements
```

Sources: [run.py:112-113](), [run.py:142-210]()

Each task implements:
- **preprocess_single**: Processes single examples from the dataset.
- **preprocess_batched**: Processes batched examples for training or evaluation.
- **infer**: Performs model inference with preprocessed inputs.
- **postprocess_tpu/cpu**: Post-processes model outputs on TPU or CPU.
- **evaluate**: Evaluates model predictions against ground truth.

### Configuration System

The configuration system is a hierarchical structure that defines all aspects of model, training, and evaluation:

```mermaid
flowchart TD
    Config["Config"] --> ModelConfig["model: dict"]
    Config --> TaskConfig["task: dict"]
    Config --> DatasetConfig["dataset: dict"]
    Config --> TrainConfig["train: dict"]
    Config --> EvalConfig["eval: dict"]
    Config --> OptConfig["optimization: dict"]
    
    ModelConfig --> ModelName["name = 'encoder_ar_decoder'"]
    ModelConfig --> EncoderType["encoder_variant = 'vit-b'"]
    ModelConfig --> ImageSize["image_size = [640, 640]"]
    ModelConfig --> MaxSeqLen["max_seq_len = 100"]
    ModelConfig --> VocabSize["vocab_size = 2000"]
    
    TaskConfig --> TaskName["name = 'object_detection'"]
    TaskConfig --> QuantBins["quantization_bins = 1000"]
    TaskConfig --> MaxInstances["max_instances_per_image = 100"]
    
    DatasetConfig --> DatasetName["name = 'coco/2017'"]
    DatasetConfig --> TrainFiles["train_file_pattern = '*.tfrecord'"]
    DatasetConfig --> ValFiles["val_file_pattern = '*.tfrecord'"]
    
    TrainConfig --> BatchSize["batch_size = 64"]
    TrainConfig --> Epochs["epochs = 20"]
    TrainConfig --> CheckpointEpochs["checkpoint_epochs = 1"]
    
    EvalConfig --> EvalBatchSize["batch_size = 8"]
    EvalConfig --> EvalSteps["steps = 1000"]
    
    OptConfig --> Optimizer["optimizer = 'adam'"]
    OptConfig --> LearningRate["learning_rate = 0.0001"]
    OptConfig --> WarmupEpochs["warmup_epochs = 1"]
```

Sources: [run.py:272-293](), [README.md:93-101]()

## Execution Flow

The execution flow in Pix2Seq is orchestrated by the `run.py` script, which handles both training and evaluation modes:

```mermaid
flowchart TD
    Start["Start run.py"] --> ParseArgs["Parse Command Line Args"]
    ParseArgs --> LoadConfig["Load Configuration"]
    LoadConfig --> BuildStrategy["Build Distribution Strategy"]
    BuildStrategy --> BuildTasks["Build Tasks & Datasets"]
    BuildTasks --> CheckMode{"Mode?"}
    
    CheckMode -- "train" --> StartTraining["Start Training Loop"]
    CheckMode -- "eval" --> StartEval["Start Evaluation Loop"]
    
    subgraph Training["Training Loop"]
        InitModel["Initialize Model"] --> InitTrainer["Initialize Trainer"]
        InitTrainer --> DataIterator["Create Data Iterator"]
        DataIterator --> TrainStep["Run train_step"]
        TrainStep --> ComputeLoss["Compute Loss"]
        ComputeLoss --> OptimizeStep["Optimizer Step"]
        OptimizeStep --> SaveCheckpoint["Save Checkpoint"]
        SaveCheckpoint --> ReportMetrics["Report Metrics"]
        ReportMetrics --> CheckTrainDone{"Training Complete?"}
        CheckTrainDone -- "No" --> TrainStep
        CheckTrainDone -- "Yes" --> EndTraining["End Training"]
    end
    
    subgraph Evaluation["Evaluation Loop"]
        LoadModel["Load Model"] --> RestoreCheckpoint["Restore Checkpoint"]
        RestoreCheckpoint --> EvalDataset["Create Evaluation Dataset"]
        EvalDataset --> EvalStep["Run eval_step"]
        EvalStep --> PostProcess["Post-process Outputs"]
        PostProcess --> ComputeMetrics["Compute Metrics"]
        ComputeMetrics --> CheckEvalDone{"Evaluation Complete?"}
        CheckEvalDone -- "No" --> EvalStep
        CheckEvalDone -- "Yes" --> EndEval["End Evaluation"]
    end
    
    StartTraining --> Training
    StartEval --> Evaluation
```

Sources: [run.py:214-264](), [run.py:138-210]()

### Training Process

The training process in `run.py` has these key stages:

1. **Initialization**: Build distribution strategy, load configuration, and create tasks and datasets
2. **Model Creation**: Initialize model and trainer under strategy scope
3. **Training Loop**: Process batches, compute losses, update model parameters
4. **Checkpointing**: Save model state at regular intervals
5. **Metrics Reporting**: Track and report training metrics

Sources: [run.py:214-264]()

### Evaluation Process

The evaluation process follows a similar structure:

1. **Initialization**: Build distribution strategy, load configuration, and create tasks and datasets
2. **Model Restoration**: Load model weights from checkpoints
3. **Evaluation Loop**: Process evaluation batches, generate predictions
4. **Post-processing**: Transform raw model outputs into task-specific predictions
5. **Metrics Computation**: Calculate evaluation metrics for the task

Sources: [run.py:138-210]()

## Multi-Task Training and Evaluation

Pix2Seq supports multi-task training and evaluation by mixing datasets and tasks:

```mermaid
flowchart TD
    subgraph DatasetMixing["Dataset Mixing"]
        DS1["Dataset 1"] --> DSWeight1["Weight 1"]
        DS2["Dataset 2"] --> DSWeight2["Weight 2"]
        DS3["Dataset 3"] --> DSWeight3["Weight 3"]
        DSWeight1 --> MixedDS["Mixed Dataset"]
        DSWeight2 --> MixedDS
        DSWeight3 --> MixedDS
    end
    
    subgraph TaskProcessing["Task Processing"]
        Task1["Task 1"] --> Preprocess1["Preprocess Function 1"]
        Task2["Task 2"] --> Preprocess2["Preprocess Function 2"]
        Task3["Task 3"] --> Preprocess3["Preprocess Function 3"]
    end
    
    subgraph ModelTraining["Model Training"]
        MixedDS --> TrainingBatch["Training Batch"]
        TrainingBatch --> TaskSelector["Task Selector"]
        TaskSelector --> SelectedPreprocess["Selected Preprocess"]
        SelectedPreprocess --> ModelForward["Model Forward Pass"]
        ModelForward --> TaskLoss["Task-Specific Loss"]
        TaskLoss --> Optimizer["Optimizer Step"]
    end
    
    DatasetMixing --> ModelTraining
    TaskProcessing --> ModelTraining
```

Sources: [run.py:76-135](), [README.md:53-58]()

## Connecting Architectural Components to Code

To better understand how the architectural components map to the actual codebase, here's a mapping between the key classes and their roles:

```mermaid
classDiagram
    class run.py {
        +main()
        +build_tasks_and_datasets()
        +perform_training()
        +perform_evaluation()
    }
    
    class Model {
        +__init__(config)
        +call(images, seq, training)
        +infer(images, prompt_seq, encoded)
    }
    
    class ARTrainer {
        +__init__(config)
        +compute_loss(preprocess_outputs)
        +train_step(examples, tasks, strategy)
    }
    
    class VisionTransformer {
        +__init__(config)
        +call(x, training)
    }
    
    class ResNetTransformer {
        +__init__(config)
        +call(x, training)
    }
    
    class FIT {
        +__init__(config)
        +call(x, y, training)
    }
    
    class AutoregressiveDecoder {
        +__init__(config)
        +call(tokens, encoded, training)
        +infer(prompt, encoded, max_seq_len)
    }
    
    class Task {
        +preprocess_single(dataset)
        +preprocess_batched(examples, training)
        +infer(model, inputs)
        +postprocess_tpu(outputs)
        +postprocess_cpu(outputs)
        +evaluate(results)
    }
    
    class Dataset {
        +pipeline(process_single_example, batch_size)
    }
    
    run.py --> Model : creates
    run.py --> ARTrainer : creates
    run.py --> Task : creates
    run.py --> Dataset : creates
    
    Model --> VisionTransformer : may use
    Model --> ResNetTransformer : may use
    Model --> FIT : may use
    Model --> AutoregressiveDecoder : uses
    
    ARTrainer --> Model : uses
```

Sources: [run.py:76-135](), [run.py:214-264](), [models/ar_model.py:32-176]()

## Summary

The Pix2Seq system architecture is built around a unified approach to computer vision tasks:

1. **Core Architecture**: Image encoder + autoregressive decoder for sequence generation
2. **Flexibility**: Multiple encoder options (ViT, ResNet, FIT) and task implementations
3. **Unified Interface**: Common sequence generation interface for different vision tasks
4. **Configuration-Driven**: Extensive configuration options for model, training, and tasks
5. **Distributed Training**: Support for TPUs and GPUs through TensorFlow distribution strategies

This architecture enables Pix2Seq to approach diverse computer vision tasks through a single, coherent framework while allowing for task-specific customizations through the configuration system.

Sources: [README.md:1-20](), [models/ar_model.py:16-34](), [run.py:16-20]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colabs/pix2seq_finetuning_object_detection.ipynb](colabs/pix2seq_finetuning_object_detection.ipynb)
- [colabs/pix2seq_inference_multitask.ipynb](colabs/pix2seq_inference_multitask.ipynb)
- [colabs/pix2seq_inference_object_detection.ipynb](colabs/pix2seq_inference_object_detection.ipynb)
- [configs/dataset_configs.py](configs/dataset_configs.py)

</details>



This guide helps you set up the Pix2Seq repository and start using it for various computer vision tasks through a unified sequence-based approach. Pix2Seq transforms traditional computer vision tasks (object detection, instance segmentation, keypoint detection, and image captioning) into sequence generation problems, providing a consistent and flexible interface.

For detailed information about the core architecture and concepts behind Pix2Seq, see [Overview](#1) and [Core Components](#3).

## Installation

First, install the Pix2Seq repository and its dependencies:

```bash
git clone https://github.com/google-research/pix2seq.git
pip install -r requirements.txt
```

Download COCO annotations for evaluation:

```bash
annotations_dir=/tmp/coco_annotations
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/captions_train2017_eval_compatible.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/captions_val2017_eval_compatible.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/instances_train2017.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/instances_val2017.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/person_keypoints_train2017.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/person_keypoints_val2017.json -P $annotations_dir
```

If accessing pretrained checkpoints is slow, you can download them with `gsutil cp -r gs://cloud_folder local_folder`.

Sources: [README.md:72-91]()

## Inference Examples

### Object Detection

Pix2Seq provides pre-trained models for object detection with various backbones:

| Backbone | Image size | COCO AP | Checkpoint location |
|----------|------------|---------|---------------------|
| ResNet-50 | 640x640 | 39.1 | gs://pix2seq/coco_det_finetune/resnet_640x640 |
| ViT-B | 640x640 | 44.2 | gs://pix2seq/coco_det_finetune/vit_b_640x640 |
| ViT-L | 640x640 | 47.6 | gs://pix2seq/coco_det_finetune/vit_l_640x640 |

Here's how to run inference with a pre-trained object detection model:

```python
import tensorflow as tf
import numpy as np
from PIL import Image
import json
import os
import ml_collections
from models import ar_model as model_lib
from data import data_utils
from tasks.object_detection import TaskObjectDetection
from tasks.visualization import vis_utils

# Load model configuration
model_dir = 'gs://pix2seq/coco_det_finetune/resnet_640x640'
with tf.io.gfile.GFile(os.path.join(model_dir, 'config.json'), 'r') as f:
  config = ml_collections.ConfigDict(json.loads(f.read()))

# Set batch size to 1 for inference
config.eval.batch_size = 1
config.task.vocab_id = 10  # object_detection task vocab id

# Create task and model
task = TaskObjectDetection(config)
model = model_lib.Model(config)

# Restore checkpoint
checkpoint = tf.train.Checkpoint(
    model=model, global_step=tf.Variable(0, dtype=tf.int64))
ckpt = tf.train.latest_checkpoint(model_dir)
checkpoint.restore(ckpt).expect_partial()

# Load and preprocess image
image = np.array(Image.open('your_image.jpg'))
features = {
    'image': tf.image.convert_image_dtype(image, tf.float32),
    'image/id': 0,
    'orig_image_size': tf.shape(image)[0:2],
}
n_instance = config.task.max_instances_per_image_test
labels = {
    'label': tf.zeros([n_instance], tf.int64),
    'bbox': tf.zeros([n_instance, 4], tf.float32),
    'is_crowd': tf.zeros([n_instance], tf.bool),
    'area': tf.zeros([n_instance]),
}

# Preprocess for evaluation
features, labels = data_utils.preprocess_eval(
    features, labels,
    max_image_size=config.model.image_size,
    max_instances_per_image=n_instance,
    object_coordinate_keys=('bbox',))

# Batch for model
features = {k: tf.expand_dims(v, 0) for k, v in features.items()}
labels = {k: tf.expand_dims(v, 0) for k, v in labels.items()}
preprocessed_outputs = (features['image'], None, (features, labels))

# Run inference
infer_outputs = task.infer(model, preprocessed_outputs)
results = task.postprocess_tpu(*infer_outputs)

# Visualize results
vis = vis_utils.visualize_boxes_and_labels_on_image_array(
    image=np.array(image),
    boxes=results[3][0],  # pred_bboxes_rescaled
    classes=results[4][0],  # pred_classes
    scores=results[5][0],  # scores
    category_index=task._category_names,
    use_normalized_coordinates=False,
    min_score_thresh=0.5)
```

Sources: [colabs/pix2seq_inference_object_detection.ipynb:69-130](), [README.md:38-51]()

### Multi-task Inference

Pix2Seq provides models trained on multiple tasks simultaneously:

| Backbone | Image size | Checkpoint location |
|----------|------------|---------------------|
| ViT-B | 640x640 | gs://pix2seq/multi_task/ckpt/vit_b_640x640 |
| ViT-B | 1024x1024 | gs://pix2seq/multi_task/ckpt/vit_b_1024x1024 |

Here's an example of using a multi-task model:

```python
import tensorflow as tf
import numpy as np
import copy
from PIL import Image

from configs import config_multi_task
from tasks import task as task_lib
from models import ar_model as model_lib
from data import data_utils

# Load multi-task configuration
config = config_multi_task.get_config('object_detection@coco/2017_object_detection+' +
                                     'instance_segmentation@coco/2017_instance_segmentation+' +
                                     'keypoint_detection@coco/2017_keypoint_detection+' +
                                     'captioning@coco/2017_captioning,vit-b')
config.training = False

# Restore checkpoint
model = model_lib.Model(config)
checkpoint = tf.train.Checkpoint(
    model=model, global_step=tf.Variable(0, dtype=tf.int64))
model_dir = 'gs://pix2seq/multi_task/ckpt/vit_b_640x640'
ckpt = tf.train.latest_checkpoint(model_dir)
checkpoint.restore(ckpt).expect_partial()

# Helper function to get task-specific config and task
def get_task_config_and_infer_fn(config, task_name):
  tconfig = copy.deepcopy(config)
  for t in config.tasks:
    if t['name'] == task_name:
      tconfig.task = t
  for d in config.datasets:
    if d['name'] == task_name:
      tconfig.dataset = d
      
  task = task_lib.TaskRegistry.lookup(task_name)(tconfig)
  
  @tf.function
  def infer(model, preprocessed_outputs):
    return task.infer(model, preprocessed_outputs)
    
  return tconfig, task, infer

# Get task configuration, task instance, and inference function
config_det, task_det, infer_det = get_task_config_and_infer_fn(config, "object_detection")

# Prepare image for inference (similar to single-task example)
# ...

# Run inference for object detection
infer_outputs = infer_det(model, preprocessed_outputs)
results = task_det.postprocess_tpu(*infer_outputs)

# For other tasks, get their configurations and inference functions:
# - "instance_segmentation"
# - "keypoint_detection" 
# - "captioning"
```

Sources: [colabs/pix2seq_inference_multitask.ipynb:114-185](), [README.md:53-64]()

## Inference Workflow Diagram

The following diagram illustrates the workflow for running inference with Pix2Seq:

```mermaid
flowchart LR
    subgraph InputStage["Input Stage"]
        img["Input Image"] --> preprocess["data_utils.preprocess_eval()"]
    end
    
    subgraph LoadModel["Model Loading"]
        config["ml_collections.ConfigDict"] --> model["model_lib.Model()"]
        ckpt["Checkpoint"] --> restore["checkpoint.restore()"]
    end
    
    subgraph InferenceStage["Inference Stage"]
        task["task_lib.TaskRegistry.lookup()"] --> infer["task.infer()"]
        model --> infer
        preprocess --> infer
        infer --> postprocess["task.postprocess_tpu()"]
    end
    
    subgraph OutputStage["Output Stage"]
        postprocess --> visualize["vis_utils.visualize_boxes_and_labels_on_image_array()"]
    end
```

Sources: [colabs/pix2seq_inference_object_detection.ipynb:69-130](), [colabs/pix2seq_inference_multitask.ipynb:138-147]()

## Fine-tuning Guide

You can fine-tune Pix2Seq models on your own datasets. This section demonstrates how to do this with a custom dataset for object detection.

### 1. Define a Custom Dataset

First, create a Dataset class that extracts features and labels from your data format:

```python
from data.dataset import Dataset
import tensorflow as tf
import numpy as np

class CustomDataset(Dataset):
  def extract(self, example, training):
    """Extracts needed features & annotations into a flat dictionary."""
    # These features are needed by the object detection task
    features = {
        'image': tf.image.convert_image_dtype(example['image'], tf.float32),
        'image/id': 0,  # dummy int
    }

    # The following labels are needed by the object detection task
    label = example['objects']['label'] + 1  # 0 is reserved for padding
    bbox = example['objects']['bbox']

    # Compute areas for each bounding box
    def get_area(bboxes):
      return np.asarray([
          (b[2] - b[0]) * (b[3] - b[1]) for b in bboxes], dtype=np.int32)

    areas = tf.numpy_function(get_area, (bbox,), (tf.int32,))
    areas = tf.reshape(areas, [tf.shape(label)[0]])

    labels = {
        'label': label,
        'bbox': bbox,
        'area': areas,
        'is_crowd': tf.zeros_like(label, tf.bool),
    }
    return features, labels
```

### 2. Configure Fine-tuning

Set up a configuration for fine-tuning:

```python
import ml_collections
import json
import os

# Load configuration from a pretrained model
pretrained_model_dir = 'gs://pix2seq/obj365_pretrain/resnet_640x640_b256_s400k/'
with tf.io.gfile.GFile(os.path.join(pretrained_model_dir, 'config.json'), 'r') as f:
  config = ml_collections.ConfigDict(json.loads(f.read()))

# Update configuration for your dataset
config.dataset.tfds_name = 'your_dataset_name'  # If using TF Datasets
config.dataset.batch_duplicates = 1
config.dataset.coco_annotations_dir = None

# Configure the task
config.task.name = 'object_detection'
config.task.vocab_id = 10  # Object detection task vocab ID
config.task.max_instances_per_image_test = 10
config.tasks = [config.task]

# Update model and training parameters
config.model.name = 'encoder_ar_decoder'
config.model.pretrained_ckpt = pretrained_model_dir
config.train.batch_size = 8
config.optimization.learning_rate = 3e-5
config.optimization.warmup_steps = 10
```

### 3. Run Fine-tuning

Train the model on your dataset:

```python
import tensorflow as tf
from models import model_lib
import utils

# Build distributed strategy
strategy = utils.build_strategy()

with strategy.scope():
  # Initialize dataset
  dataset = CustomDataset(config)
  
  # Get task
  task = task_lib.TaskRegistry.lookup(config.task.name)(config)
  tasks = [task]
  
  # Create dataset pipeline
  ds = dataset.pipeline(
      process_single_example=task.preprocess_single,
      global_batch_size=config.train.batch_size,
      training=True)
  
  # Setup trainer
  trainer = model_lib.TrainerRegistry.lookup(config.model.name)(
      config, model_dir='your_model_dir')
  data_iterator = iter(ds)
  
  # Training loop with tf.function for efficiency
  steps_per_loop = 10
  train_steps = 1000  # Set to desired number of steps
  
  @tf.function
  def train_multiple_steps(iterator, tasks):
    train_step = lambda xs, ts=tasks: trainer.train_step(xs, ts, strategy)
    for _ in tf.range(steps_per_loop):
      strategy.run(train_step, (next(iterator),))
  
  global_step = trainer.optimizer.iterations
  cur_step = global_step.numpy()
  
  while cur_step < train_steps:
    train_multiple_steps(data_iterator, tasks)
    cur_step = global_step.numpy()
    print(f"Done training {cur_step} steps.")
```

### 4. Command-line Training and Evaluation

You can also run training and evaluation using the command-line interface:

For training:
```bash
python run.py --mode=train --model_dir=/tmp/model_dir --config=configs/config_det_finetune.py --config.train.batch_size=32 --config.train.epochs=20 --config.optimization.learning_rate=3e-5
```

For evaluation:
```bash
python run.py --mode=eval --model_dir=/tmp/model_dir --config=configs/config_det_finetune.py --config.eval.batch_size=40
```

Sources: [colabs/pix2seq_finetuning_object_detection.ipynb:148-230](), [README.md:93-114]()

## Fine-tuning Workflow Diagram

This diagram illustrates the workflow for fine-tuning Pix2Seq models:

```mermaid
flowchart TD
    subgraph DatasetSetup["Dataset Setup"]
        customDS["CustomDataset class"] -->|"extract()"| features["Features & Labels"]
        features --> preprocess["task.preprocess_single()"]
        preprocess --> pipeline["dataset.pipeline()"]
    end
    
    subgraph ModelSetup["Model Setup"]
        config["ConfigDict"] --> modelConfig["Model Configuration"]
        pretrained["Pretrained Checkpoint"] --> restore["Load Weights"]
        modelConfig --> trainer["model_lib.TrainerRegistry.lookup()"]
        restore --> trainer
    end
    
    subgraph TrainingLoop["Training Loop"]
        pipeline --> dataIter["Iterator"]
        trainer --> trainStep["trainer.train_step()"]
        dataIter --> trainStep
        trainStep --> checkpoint["Save Checkpoint"]
        checkpoint --> trainStep
    end
    
    subgraph EvaluationFlow["Evaluation"]
        checkpoint --> evalModel["Evaluation Model"]
        evalData["Evaluation Dataset"] --> evalInfer["task.infer()"]
        evalModel --> evalInfer
        evalInfer --> metrics["Compute Metrics"]
    end
```

Sources: [colabs/pix2seq_finetuning_object_detection.ipynb:765-807](), [README.md:93-104]()

## Pix2Seq Sequence Generation Concept

The following diagram illustrates how Pix2Seq transforms vision tasks into sequence generation problems:

```mermaid
flowchart LR
    subgraph InputProcessing["Input Processing"]
        img["Input Image"] --> encoder["Image Encoder\n(ViT/ResNet/FIT)"]
        encoder --> features["Image Features"]
    end
    
    subgraph SequenceGeneration["Sequence Generation"]
        features --> arDecoder["AutoregressiveDecoder"]
        taskPrompt["Task-Specific Prompt"] --> arDecoder
        arDecoder --> outputSeq["Generated Token Sequence"]
    end
    
    subgraph TaskProcessing["Task-Specific Interpretation"]
        outputSeq --> objDet["Object Detection\n(class, x1, y1, x2, y2)"]
        outputSeq --> instSeg["Instance Segmentation\n(mask points)"]
        outputSeq --> keypoints["Keypoint Detection\n(keypoint coordinates)"]
        outputSeq --> caption["Image Captioning\n(text tokens)"]
    end
```

Sources: [README.md:3-11]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_det_finetune.py](configs/config_det_finetune.py)
- [configs/config_multi_task.py](configs/config_multi_task.py)
- [requirements.txt](requirements.txt)

</details>



This page provides detailed instructions for installing the Pix2Seq repository and setting up its dependencies. Pix2Seq is a codebase that transforms computer vision tasks into sequence generation problems using generative modeling (both autoregressive and diffusion models). For an overview of Pix2Seq concepts, see [Overview](#1).

## System Requirements

Before installing Pix2Seq, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Python      | Python 3.6+ |
| GPU/TPU     | Recommended for training models |
| Storage     | At least 10GB for code, dependencies, and basic checkpoints |
| Memory      | At least 8GB RAM, 16GB+ recommended for larger models |

Sources: [README.md:3-4]()

## Installation Steps

### 1. Clone the Repository

First, clone the Pix2Seq repository from GitHub:

```bash
git clone https://github.com/google-research/pix2seq.git
```

Sources: [README.md:73]()

### 2. Install Dependencies

Navigate to the cloned directory and install the required dependencies:

```bash
cd pix2seq
pip install -r requirements.txt
```

The primary dependencies include:

| Package | Purpose |
|---------|---------|
| tensorflow | Core deep learning framework |
| ml-collections | Configuration management |
| matplotlib | Visualization utilities |
| tensorflow-datasets | Dataset loading utilities |
| tensorflow-addons | Additional TensorFlow operations |
| tensorflow-text | Text processing for captioning tasks |
| pycocotools | COCO dataset utilities |
| scikit-image | Image processing utilities |

Sources: [README.md:74](), [requirements.txt:1-8]()

## Installation Workflow

```mermaid
flowchart TD
    subgraph "Installation Process"
        A["Clone Repository"] --> B["Install Dependencies"]
        B --> C["Download COCO Annotations"]
        C --> D["Setup Pretrained Checkpoints"]
        D --> E["System Ready for Use"]
    end

    subgraph "Optional Steps"
        F["Manual Checkpoint Download"] -.-> D
        G["Configure Distributed Training"] -.-> E
    end
```

Sources: [README.md:69-92]()

## Downloading Required Data

For most tasks, you'll need to download the COCO annotations:

```bash
# Create annotations directory
annotations_dir=/tmp/coco_annotations
mkdir -p $annotations_dir

# Download annotations
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/captions_train2017_eval_compatible.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/captions_val2017_eval_compatible.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/instances_train2017.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/instances_val2017.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/person_keypoints_train2017.json -P $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/person_keypoints_val2017.json -P $annotations_dir
```

By default, the configuration files expect annotations in `/tmp/coco_annotations`, but you can modify this path in the configuration files as needed.

Sources: [README.md:77-87]()

## System Components and Installation Relationship

```mermaid
graph TD
    subgraph "Code Installation"
        Repo["GitHub Repository"] --> |"git clone"| LocalRepo["Local Repository"]
        LocalRepo --> |"pip install -r"| ReqFile["requirements.txt"]
        ReqFile --> |"installs"| Dependencies["Python Dependencies"]
    end
    
    subgraph "Data Installation"
        GStor["Google Cloud Storage"] --> |"wget"| Annotations["COCO Annotations"]
        GStor --> |"gsutil cp"| Checkpoints["Pretrained Checkpoints"]
    end
    
    subgraph "Configuration"
        ConfigFile["Configuration Files"] --> |"references"| Annotations
        ConfigFile --> |"references"| Checkpoints
        LocalRepo --> ConfigFile
    end
    
    subgraph "Ready System"
        Dependencies --> SystemReady["System Ready"]
        Annotations --> SystemReady
        Checkpoints --> SystemReady
        ConfigFile --> SystemReady
    end
```

Sources: [README.md:69-92](), [configs/config_det_finetune.py:100-102](), [configs/config_multi_task.py:238-240]()

## Setting Up Pretrained Checkpoints

Pix2Seq provides various pretrained checkpoints for different tasks and model architectures. By default, the system will download checkpoints from Google Cloud Storage automatically when needed.

If you experience slow downloads or connectivity issues, you can manually download the checkpoints:

```bash
# Example: Download ResNet checkpoint for object detection
gsutil cp -r gs://pix2seq/obj365_pretrain/resnet_640x640_b256_s400k /path/to/local_checkpoints

# Example: Download ViT-B checkpoint for multi-task models
gsutil cp -r gs://pix2seq/multi_task/ckpt/vit_b_640x640 /path/to/local_checkpoints
```

After downloading, update the configuration file to point to the local checkpoint path by modifying the `pretrained_ckpt` in the model configuration.

Sources: [README.md:89-90](), [configs/config_det_finetune.py:101](), [configs/config_multi_task.py:208]()

## Checkpoint Configuration Mapping

```mermaid
flowchart LR
    subgraph "Checkpoint Access System"
        ConfigObj["get_config()"] --> ModelConfig["model.pretrained_ckpt"]
        ModelConfig --> CheckpointFunc["get_obj365_pretrained_checkpoint()"]
        CheckpointFunc --> CloudPath["Google Cloud Storage Path"]
        CloudPath --> |"auto download or manual copy"| LocalPath["Local Checkpoint Path"]
    end
    
    subgraph "Encoder Variants"
        EncVar["encoder_variant"] --> |"'resnet'"| ResNet["ResNet Checkpoint"]
        EncVar --> |"'resnet-c'"| ResNetC["ResNet-C Checkpoint"]
        EncVar --> |"'vit-b'"| VitB["ViT-B Checkpoint"]
        EncVar --> |"'vit-l'"| VitL["ViT-L Checkpoint"]
    end
    
    CheckpointFunc --- EncVar
```

Sources: [configs/config_det_finetune.py:146-157](), [configs/config_multi_task.py:258-269]()

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| Checkpoint download failures | Manually download checkpoints and update config files |
| NcclAllReduce error during training | Try a different `cross_device_ops` for `tf.distribute.MirroredStrategy` in utils.py:build_strategy function |
| Missing COCO annotations | Ensure annotations are downloaded to the correct path specified in config files |
| Dependency version conflicts | Consider creating a virtual environment before installation |

Sources: [README.md:89-92]()

## Verifying Installation

After completing the installation, you can verify that everything is working correctly by running a simple evaluation with a pretrained model:

```bash
python3 run.py --mode=eval --model_dir=/tmp/pix2seq_eval --config=configs/config_det_finetune.py --config.eval.batch_size=2 --config.eval.steps=1
```

This will perform a single evaluation step using a pretrained object detection model, which should complete successfully if your installation is correct.

Sources: [README.md:107-111]()

---

# Page: Inference Examples

# Inference Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colabs/pix2seq_finetuning_object_detection.ipynb](colabs/pix2seq_finetuning_object_detection.ipynb)
- [colabs/pix2seq_inference_multitask.ipynb](colabs/pix2seq_inference_multitask.ipynb)
- [colabs/pix2seq_inference_object_detection.ipynb](colabs/pix2seq_inference_object_detection.ipynb)
- [configs/dataset_configs.py](configs/dataset_configs.py)

</details>



This document provides a practical guide to performing inference with pre-trained Pix2Seq models. You'll learn how to run inference for various computer vision tasks including object detection, instance segmentation, keypoint detection, and image captioning using the Pix2Seq unified sequence interface.

For instructions on fine-tuning models on custom datasets, see [Fine-tuning Guide](#2.3).

## Available Pre-trained Models

Pix2Seq provides a variety of pre-trained models for different tasks.

### Object Detection Models

| Backbone       | Total params (M) | Image size | COCO AP | Google cloud storage location |
|----------------|------------------|------------|---------|-------------------------------|
| ResNet-50      | 36.6             | 640x640    | 39.1    | gs://pix2seq/coco_det_finetune/resnet_640x640 |
| ResNet-50      | 36.6             | 1024x1024  | 41.7    | gs://pix2seq/coco_det_finetune/resnet_1024x1024 |
| ResNet-50      | 36.6             | 1333x1333  | 42.6    | gs://pix2seq/coco_det_finetune/resnet_1333x1333 |
| ResNet-50 (C4) | 84.7             | 640x640    | 44.7    | gs://pix2seq/coco_det_finetune/resnetc_640x640 |
| ResNet-50 (C4) | 84.7             | 1024x1024  | 46.9    | gs://pix2seq/coco_det_finetune/resnetc_1024x1024 |
| ResNet-50 (C4) | 84.7             | 1333x1333  | 47.3    | gs://pix2seq/coco_det_finetune/resnetc_1333x1333 |
| ViT-B          | 115.2            | 640x640    | 44.2    | gs://pix2seq/coco_det_finetune/vit_b_640x640 |
| ViT-B          | 115.2            | 1024x1024  | 46.5    | gs://pix2seq/coco_det_finetune/vit_b_1024x1024 |
| ViT-B          | 115.2            | 1333x1333  | 47.1    | gs://pix2seq/coco_det_finetune/vit_b_1333x1333 |
| ViT-L          | 341.2            | 640x640    | 47.6    | gs://pix2seq/coco_det_finetune/vit_l_640x640 |
| ViT-L          | 341.2            | 1024x1024  | 49.2    | gs://pix2seq/coco_det_finetune/vit_l_1024x1024 |
| ViT-L          | 341.2            | 1333x1333  | 50.0    | gs://pix2seq/coco_det_finetune/vit_l_1333x1333 |

Sources: [README.md:39-51]()

### Multi-task Models

Models jointly trained on COCO object detection, instance segmentation, captioning, and keypoint detection:

| Backbone | Total params (M) | Image size | COCO AP | Google cloud storage location |
|----------|------------------|------------|---------|-------------------------------|
| ViT-B    | 115.2            | 640x640    | 44.2    | gs://pix2seq/multi_task/ckpt/vit_b_640x640 |
| ViT-B    | 115.2            | 1024x1024  | 46.5    | gs://pix2seq/multi_task/ckpt/vit_b_1024x1024 |

Sources: [README.md:58-59](), [colabs/pix2seq_inference_multitask.ipynb:38-41]()

## Inference Workflow

The general workflow for performing inference with Pix2Seq models follows these steps:

```mermaid
flowchart LR
    A["Load Pre-trained Model"] --> B["Prepare Input Image"]
    B --> C["Preprocess Image"]
    C --> D["Run Inference"]
    D --> E["Postprocess Results"]
    E --> F["Visualize/Use Results"]
```

## Object Detection Inference

Here's a step-by-step example of performing object detection inference using a Colab notebook:

### 1. Import Required Libraries

```python
import numpy as np
import tensorflow as tf
from PIL import Image
import requests
import json
import os
import sys

from models import ar_model as model_lib
from data import data_utils
from tasks.object_detection import TaskObjectDetection
from tasks.visualization import vis_utils
```

Sources: [colabs/pix2seq_inference_object_detection.ipynb:70-91]()

### 2. Load a Pre-trained Model

```python
model_dir = 'gs://pix2seq/coco_det_finetune/resnet_640x640'
with tf.io.gfile.GFile(os.path.join(model_dir, 'config.json'), 'r') as f:
    config = ml_collections.ConfigDict(json.loads(f.read()))

# Set batch size to 1
config.eval.batch_size = 1
# Remove annotation filepaths
config.dataset.coco_annotations_dir = None
# Update config fields
config.task.vocab_id = 10  # object_detection task vocab id
config.training = False

task = TaskObjectDetection(config)
model = model_lib.Model(config)
checkpoint = tf.train.Checkpoint(
    model=model, global_step=tf.Variable(0, dtype=tf.int64))
ckpt = tf.train.latest_checkpoint(model_dir)
checkpoint.restore(ckpt).expect_partial()
```

Sources: [colabs/pix2seq_inference_object_detection.ipynb:104-129]()

### 3. Load Category Names for Visualization

```python
categories_str = '{...}' # COCO categories JSON
categories_dict = json.loads(categories_str)
categories_dict = {c['id']: c for c in categories_dict['categories']}
```

Sources: [colabs/pix2seq_inference_object_detection.ipynb:141-144]()

### 4. Perform Inference on an Image

```python
# Function to preprocess the image (simplified)
def get_preprocessed_outputs(image, image_id, config):
    # Convert image to proper format
    # Apply preprocessing
    # Return preprocessed outputs
    
# Function to visualize results (simplified)
def visualize_detection(results, image, category_names):
    # Extract predictions
    # Draw bounding boxes and labels
    # Return visualization

# Load an image
image = Image.open(image_path)
# Preprocess the image
preprocessed_outputs = get_preprocessed_outputs(image, image_id, config)
# Run inference
infer_outputs = task.infer(model, preprocessed_outputs)
# Postprocess results
results = task.postprocess_tpu(*infer_outputs)
# Visualize results
vis = visualize_detection(results, np.array(image), categories_dict)
# Display the image
Image.fromarray(vis)
```

The inference process uses the model's autoregressive sequence generation capabilities to predict bounding boxes and class labels.

Sources: [colabs/pix2seq_inference_object_detection.ipynb:148-558]()

## Multi-task Inference

Pix2Seq's unified sequence interface allows a single model to perform multiple vision tasks. Here's how to run inference for different tasks using the multi-task model:

### 1. Load the Multi-task Model

```python
config = config_multi_task.get_config('object_detection@coco/2017_object_detection+instance_segmentation@coco/2017_instance_segmentation+keypoint_detection@coco/2017_keypoint_detection+captioning@coco/2017_captioning,vit-b')
config.training = False

# Restore checkpoint
model = model_lib.Model(config)
checkpoint = tf.train.Checkpoint(
    model=model, global_step=tf.Variable(0, dtype=tf.int64))
model_dir = 'gs://pix2seq/multi_task/ckpt/vit_b_640x640'
ckpt = tf.train.latest_checkpoint(model_dir)
checkpoint.restore(ckpt).expect_partial()
```

Sources: [colabs/pix2seq_inference_multitask.ipynb:116-126]()

### 2. Configure Task-specific Functions

```python
# Create task-specific configurations and inference functions
config_det, task_det, infer_det = get_task_config_and_infer_fn(config, "object_detection")
config_seg, task_seg, infer_seg = get_task_config_and_infer_fn(config, "instance_segmentation")
config_key, task_key, infer_key = get_task_config_and_infer_fn(config, "keypoint_detection")
config_cap, task_cap, infer_cap = get_task_config_and_infer_fn(config, "captioning")
```

Sources: [colabs/pix2seq_inference_multitask.ipynb:183-186]()

### 3. Run Object Detection

```python
# Preprocess the image for object detection
preprocessed_outputs = get_preprocessed_outputs_detection(im, image_id, config_det)
# Run inference
infer_outputs_det = infer_det(model, preprocessed_outputs)
# Postprocess results
results_det = task_det.postprocess_tpu(*infer_outputs_det)
# Visualize results
vis_det = visualize_detection(results_det, np.asarray(im), task_det._category_names)
```

Sources: [colabs/pix2seq_inference_multitask.ipynb:568-574]()

### 4. Extract Bounding Box for Further Tasks

```python
# Get a bounding box for a specific object (e.g., person)
pred_bboxes_rescaled = results_det[3].numpy().reshape((-1, 4))
pred_classes = results_det[4].numpy().reshape((-1))
person_idx = np.where(pred_classes == 1)[0][0]
bbox = list(pred_bboxes_rescaled[person_idx])
```

Sources: [colabs/pix2seq_inference_multitask.ipynb:584-592]()

### 5. Run Instance Segmentation

```python
# Preprocess the image for instance segmentation using the detected box
preprocessed_outputs = get_preprocessed_outputs_segmentation(im, image_id, bbox, config_seg)
# Run inference
infer_outputs_seg = infer_seg(model, preprocessed_outputs)
# Postprocess results
results_seg = task_seg.postprocess_tpu(*infer_outputs_seg)
# Visualize segmentation
vis_seg = visualize_segmentation(results_seg, config_seg, task_seg._category_names)
```

Sources: [colabs/pix2seq_inference_multitask.ipynb:608-614]()

### 6. Run Keypoint Detection

```python
# Preprocess the image for keypoint detection using the detected box
preprocessed_outputs = get_preprocessed_outputs_keypoint(im, image_id, bbox, config_key)
# Run inference
infer_outputs_key = infer_key(model, preprocessed_outputs)
# Postprocess results
results_key = task_key.postprocess_tpu(*infer_outputs_key)
# Visualize keypoints
vis_key = visualize_keypoint(results_key, tf.image.convert_image_dtype(np.array(im), tf.float32))
```

Sources: [colabs/pix2seq_inference_multitask.ipynb:625-632]()

### 7. Run Image Captioning

```python
# Preprocess the image for captioning
preprocessed_outputs = get_preprocessed_outputs_captioning(im, image_id, config_cap)
# Run inference
infer_outputs = infer_cap(model, preprocessed_outputs)
# Postprocess results
outputs = task_cap.postprocess_tpu(*infer_outputs)
# Display caption
print_captioning_result(outputs, task_cap._tokenizer.tokenizer)
```

Sources: [colabs/pix2seq_inference_multitask.ipynb:644-648]()

## Command-Line Inference

You can also run inference from the command line using the `run.py` script.

### Object Detection

```bash
python3 run.py --mode=eval --model_dir=/tmp/model_dir --config=configs/config_det_finetune.py --config.dataset.coco_annotations_dir=/path/to/annotations --config.eval.batch_size=40
```

Sources: [README.md:110-112]()

### Multi-task Models

#### Object Detection

```bash
config=configs/config_multi_task.py:object_detection@coco/2017_object_detection,vit-b
model_dir=/tmp/pix2seq_eval_det
# Path to save the detected boxes for evaluating other tasks
boxes_json_path=$model_dir/boxes.json
python3 run.py --config=$config --model_dir=$model_dir --mode=eval --config.task.eval_outputs_json_path=$boxes_json_path
```

Sources: [README.md:122-127]()

#### Instance Segmentation

```bash
config=configs/config_multi_task.py:instance_segmentation@coco/2017_instance_segmentation,vit-b
val_file_pattern=gs://pix2seq/multi_task/data/coco/det_boxes/vit_b_640x640/*.tfrecord
# Number of masks to aggregate. Reduce for faster but lower quality eval
num_samples=8
model_dir=/tmp/pix2seq_eval_ins
python3 run.py --config=$config --model_dir=$model_dir --mode=eval --config.dataset.val_file_pattern=$val_file_pattern --config.task.ensemble_num_samples=$num_samples
```

Sources: [README.md:139-145]()

#### Keypoint Detection

```bash
config="configs/config_multi_task.py:keypoint_detection@coco/2017_keypoint_detection,vit-b"
val_file_pattern=gs://pix2seq/multi_task/data/coco/det_boxes/vit_b_640x640/*.tfrecord
model_dir=/tmp/pix2seq_eval_key
python3 run.py --config=$config --model_dir=$model_dir --mode=eval --config.dataset.val_file_pattern=$val_file_pattern
```

Sources: [README.md:149-154]()

#### Captioning

```bash
config=configs/config_multi_task.py:captioning@coco/2017_captioning,vit-b
model_dir=/tmp/pix2seq_eval_cap
python3 run.py --config=$config --model_dir=$model_dir --mode=eval
```

Sources: [README.md:158-161]()

## Understanding the Inference Pipeline

To better understand how the Pix2Seq inference process works, here's a detailed diagram of the data flow during inference:

```mermaid
flowchart TD
    subgraph Inputs
        Image["Input Image"]
    end
    
    subgraph Preprocessing
        Image --> Resize["Resize Image"]
        Resize --> Normalize["Normalize"]
        Normalize --> Preprocess["Preprocess for Task"]
    end
    
    subgraph ModelPipeline["Model Pipeline"]
        Preprocess --> Encoder["Encoder (ViT/ResNet)"]
        Encoder --> Features["Image Features"]
        Features --> ArDecoder["Autoregressive Decoder"]
        ArDecoder --> RawSeq["Raw Output Sequence"]
    end
    
    subgraph Postprocessing["Postprocessing"]
        RawSeq --> TaskPostprocess["Task-specific Postprocessing"]
        
        TaskPostprocess --> DetBoxes["Detection: Bounding Boxes+Classes"]
        TaskPostprocess --> SegMasks["Segmentation: Masks"]
        TaskPostprocess --> KeyPoints["Keypoints: Point coordinates"]
        TaskPostprocess --> Caption["Captioning: Text"]
    end
    
    subgraph Visualization
        DetBoxes --> VisBoxes["Visualize Boxes"]
        SegMasks --> VisMasks["Visualize Masks"]
        KeyPoints --> VisKeypoints["Visualize Keypoints"]
        Caption --> DisplayCaption["Display Caption"]
    end
```

## Inference Model Architecture

The following diagram shows the key components involved in the inference process:

```mermaid
flowchart LR
    subgraph Model["Model Class Relationships"]
        ARModel["ar_model.Model"] --> Encoder["Transformer Encoder"]
        ARModel --> ARDecoder["Autoregressive Decoder"]
        
        Task["TaskObjectDetection/TaskSegmentation/etc."] --> PreprocessSingle["preprocess_single()"]
        Task --> Infer["infer()"]
        Task --> PostprocessTPU["postprocess_tpu()"]
        
        ARModel --> ModelInfer["infer()"]
        ModelInfer -.-> ARDecoder
        
        Infer -.-> ModelInfer
    end
    
    Image["Input Image"] --> PreprocessSingle
    PreprocessSingle --> ModelInfer
    ModelInfer --> PostprocessTPU
    PostprocessTPU --> Results["Task Results"]
```

This architecture enables the unified sequence interface where different vision tasks can be approached through the same sequence generation framework.

---

# Page: Fine-tuning Guide

# Fine-tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colabs/pix2seq_finetuning_object_detection.ipynb](colabs/pix2seq_finetuning_object_detection.ipynb)
- [colabs/pix2seq_inference_multitask.ipynb](colabs/pix2seq_inference_multitask.ipynb)
- [colabs/pix2seq_inference_object_detection.ipynb](colabs/pix2seq_inference_object_detection.ipynb)
- [configs/config_det_finetune.py](configs/config_det_finetune.py)
- [configs/config_multi_task.py](configs/config_multi_task.py)
- [configs/dataset_configs.py](configs/dataset_configs.py)
- [requirements.txt](requirements.txt)

</details>



This guide explains how to fine-tune pre-trained Pix2Seq models on custom datasets or specific tasks. It covers the process of taking models pre-trained on large datasets (such as Objects365) and adapting them to specific applications through additional training. For information about inference with already fine-tuned models, see [Inference Examples](#2.2).

## Overview of Fine-tuning in Pix2Seq

Fine-tuning allows you to leverage the knowledge captured in pre-trained models and adapt them to specific domains or tasks. The Pix2Seq framework supports fine-tuning for various tasks:

- Object detection
- Instance segmentation
- Keypoint detection
- Image captioning

The fine-tuning process involves selecting a pre-trained model, configuring the training parameters, and running additional training on your target dataset.

```mermaid
flowchart TD
    A["Select Pre-trained Model"] --> B["Configure Fine-tuning Parameters"]
    B --> C["Prepare Dataset"]
    C --> D["Run Training Script"]
    D --> E["Monitor Training Progress"]
    E --> F["Evaluate Fine-tuned Model"]
```

Sources: [README.md:92-101](README.md:92-101), [colabs/pix2seq_finetuning_object_detection.ipynb:194-226](colabs/pix2seq_finetuning_object_detection.ipynb:194-226)

## Prerequisites

Before fine-tuning a model, ensure you have completed the following setup:

1. Clone the repository and install dependencies:
```
git clone https://github.com/google-research/pix2seq.git
pip install -r requirements.txt
```

2. If using COCO datasets, download the necessary annotations:
```
annotations_dir=/tmp/coco_annotations
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/captions_train2017_eval_compatible.json $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/captions_val2017_eval_compatible.json $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/instances_train2017.json $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/instances_val2017.json $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/person_keypoints_train2017.json $annotations_dir
wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/person_keypoints_val2017.json $annotations_dir
```

Sources: [README.md:72-87](README.md:72-87), [requirements.txt:1-8](requirements.txt:1-8)

## Available Pre-trained Models

### Objects365 Pre-trained Models

The following models pre-trained on Objects365 serve as excellent starting points for fine-tuning:

| Backbone | Total params (M) | Image size | Google cloud storage location |
|----------|------------------|------------|-------------------------------|
| ResNet-50 | 36.6 | 640x640 | gs://pix2seq/obj365_pretrain/resnet_640x640_b256_s400k |
| ResNet-50 (C4) | 84.7 | 640x640 | gs://pix2seq/obj365_pretrain/resnetc_640x640_b256_s400k |
| ViT-B | 115.2 | 640x640 | gs://pix2seq/obj365_pretrain/vit_b_640x640_b256_s400k |
| ViT-L | 341.2 | 640x640 | gs://pix2seq/obj365_pretrain/vit_l_640x640_b256_s400k |

### COCO Fine-tuned Checkpoints

These models have already been fine-tuned on COCO and can be used for inference or further fine-tuning:

| Backbone | Image size | COCO AP | Google cloud storage location |
|----------|------------|---------|-------------------------------|
| ResNet-50 | 640x640 | 39.1 | gs://pix2seq/coco_det_finetune/resnet_640x640 |
| ResNet-50 | 1024x1024 | 41.7 | gs://pix2seq/coco_det_finetune/resnet_1024x1024 |
| ResNet-50 | 1333x1333 | 42.6 | gs://pix2seq/coco_det_finetune/resnet_1333x1333 |
| ResNet-50 (C4) | 640x640 | 44.7 | gs://pix2seq/coco_det_finetune/resnetc_640x640 |
| ResNet-50 (C4) | 1024x1024 | 46.9 | gs://pix2seq/coco_det_finetune/resnetc_1024x1024 |
| ResNet-50 (C4) | 1333x1333 | 47.3 | gs://pix2seq/coco_det_finetune/resnetc_1333x1333 |
| ViT-B | 640x640 | 44.2 | gs://pix2seq/coco_det_finetune/vit_b_640x640 |
| ViT-B | 1024x1024 | 46.5 | gs://pix2seq/coco_det_finetune/vit_b_1024x1024 |
| ViT-B | 1333x1333 | 47.1 | gs://pix2seq/coco_det_finetune/vit_b_1333x1333 |
| ViT-L | 640x640 | 47.6 | gs://pix2seq/coco_det_finetune/vit_l_640x640 |
| ViT-L | 1024x1024 | 49.2 | gs://pix2seq/coco_det_finetune/vit_l_1024x1024 |
| ViT-L | 1333x1333 | 50.0 | gs://pix2seq/coco_det_finetune/vit_l_1333x1333 |

### Multi-task Checkpoints

These models are jointly fine-tuned on COCO object detection, instance segmentation, captioning, and keypoint detection:

| Backbone | Image size | COCO AP | Google cloud storage location |
|----------|------------|---------|-------------------------------|
| ViT-B | 640x640 | 44.2 | gs://pix2seq/multi_task/ckpt/vit_b_640x640 |
| ViT-B | 1024x1024 | 46.5 | gs://pix2seq/multi_task/ckpt/vit_b_1024x1024 |

Sources: [README.md:23-59](README.md:23-59), [configs/config_det_finetune.py:144-157](configs/config_det_finetune.py:144-157), [configs/config_multi_task.py:257-284](configs/config_multi_task.py:257-284)

## Fine-tuning Process and Architecture

The Pix2Seq fine-tuning architecture is built on the encoder-decoder framework that converts vision tasks into sequence generation problems:

```mermaid
flowchart LR
    subgraph InputProcessing["Input Processing"]
        Images["Input Images"] --> ImagePreprocessing["Image Preprocessing"]
        ImagePreprocessing --> ImageAugmentation["Image Augmentation"]
    end
    
    subgraph EncoderPhase["Encoder Phase"]
        ImageAugmentation --> EncoderInput["Encoder Input"]
        EncoderInput --> Encoder["Encoder (ViT/ResNet/FIT)"]
        Encoder --> Features["Image Features"]
    end
    
    subgraph DecoderPhase["Decoder Phase"]
        Features --> DecoderInput["Decoder Input"]
        PromptSeq["Prompt Sequence"] --> DecoderInput
        DecoderInput --> ARDecoder["Autoregressive Decoder"]
        ARDecoder --> OutputSequence["Output Sequence"]
    end
    
    subgraph FineTuningComponents["Fine-tuning Components"]
        PretrainedCheckpoint["Pretrained Checkpoint"] -.-> Encoder
        PretrainedCheckpoint -.-> ARDecoder
        ConfigFile["Configuration File"] --> HyperParameters["Hyperparameters"]
        HyperParameters --> LearningRate["Learning Rate"]
        HyperParameters --> BatchSize["Batch Size"]
        HyperParameters --> Epochs["Training Epochs"]
        HyperParameters --> WeightDecay["Weight Decay"]
    end
    
    subgraph TaskSpecific["Task-Specific Processing"]
        OutputSequence --> ObjDetOutput["Object Detection\n(bbox, class)"]
        OutputSequence --> InstSegOutput["Instance Segmentation\n(bbox, mask points)"]
        OutputSequence --> KeypointOutput["Keypoint Detection\n(bbox, keypoints)"]
        OutputSequence --> CaptionOutput["Image Captioning\n(text tokens)"]
    end
```

The key components in the fine-tuning process include:

1. **Pretrained Checkpoint**: Initial model weights from pre-training on a large dataset
2. **Configuration System**: Controls model architecture, training parameters, and task-specific settings
3. **Dataset Interface**: Processes and prepares data for training
4. **Task Module**: Defines task-specific processing and evaluation metrics
5. **Training Loop**: Manages gradient updates, checkpointing, and evaluation

Sources: [README.md:92-101](README.md:92-101), [configs/config_det_finetune.py:27-142](configs/config_det_finetune.py:27-142)

## Configuration System for Fine-tuning

The configuration system in Pix2Seq uses a modular structure to control all aspects of the fine-tuning process:

```mermaid
classDiagram
    class Config {
        +dataset: dict
        +task: dict
        +model: dict
        +optimization: dict
        +train: dict
        +eval: dict
    }
    
    class ModelConfig {
        +name: str
        +image_size: tuple
        +max_seq_len: int
        +vocab_size: int
        +encoder_variant: str
        +pretrained_ckpt: str
    }
    
    class TaskConfig {
        +name: str
        +vocab_id: int
        +quantization_bins: int
        +max_instances_per_image: int
        +transforms: dict
    }
    
    class OptimizationConfig {
        +optimizer: str
        +learning_rate: float
        +end_lr_factor: float
        +warmup_epochs: int
        +weight_decay: float
    }
    
    class TrainConfig {
        +batch_size: int
        +epochs: int
        +checkpoint_epochs: int
        +loss_type: str
    }
    
    class EvalConfig {
        +checkpoint_dir: str
        +batch_size: int
        +steps: int
    }
    
    Config --> ModelConfig
    Config --> TaskConfig
    Config --> OptimizationConfig
    Config --> TrainConfig
    Config --> EvalConfig
```

The main configuration file for fine-tuning is `configs/config_det_finetune.py`. Key configuration sections include:

1. **Model Configuration**:
   - `name`: Model architecture (usually 'encoder_ar_decoder')
   - `image_size`: Input image dimensions
   - `max_seq_len`: Maximum sequence length
   - `encoder_variant`: Encoder architecture ('resnet', 'resnet-c', 'vit-b', 'vit-l')
   - `pretrained_ckpt`: Path to pre-trained checkpoint

2. **Task Configuration**:
   - `name`: Task name ('object_detection', 'instance_segmentation', etc.)
   - `vocab_id`: ID for task-specific vocabulary
   - `quantization_bins`: Number of bins for coordinate quantization
   - `max_instances_per_image`: Maximum objects per image

3. **Optimization Configuration**:
   - `optimizer`: Optimizer type ('adamw')
   - `learning_rate`: Learning rate for fine-tuning
   - `warmup_epochs`: Number of warmup epochs
   - `weight_decay`: Weight decay for regularization

4. **Training Configuration**:
   - `batch_size`: Batch size for training
   - `epochs`: Number of training epochs
   - `checkpoint_epochs`: Checkpoint frequency

5. **Evaluation Configuration**:
   - `checkpoint_dir`: Directory for checkpoints
   - `batch_size`: Batch size for evaluation
   - `steps`: Number of evaluation steps (0 for full validation set)

Sources: [configs/config_det_finetune.py:77-135](configs/config_det_finetune.py:77-135)

## Fine-tuning for Object Detection

Object detection is the most common task for fine-tuning in Pix2Seq. Here's the process:

### Modifying Configuration

First, check and modify the configuration parameters in `configs/config_det_finetune.py` if needed:

```python
# Key parameters to consider changing
encoder_variant = 'vit-b'                 # Set model architecture: 'resnet', 'resnet-c', 'vit-b', 'vit-l'
image_size = (640, 640)                   # Set image size (smaller for faster training, larger for better accuracy)
```

Important hyperparameters for fine-tuning:

```python
# Optimization settings
config.optimization = D(
    optimizer='adamw',
    learning_rate=3e-5,       # Typically 1e-5 to 3e-4 for fine-tuning
    warmup_epochs=2,          # Gradual learning rate increase
    weight_decay=0.05,        # Regularization strength
)

# Training settings
config.train = D(
    batch_size=32,            # Adjust based on available GPU memory
    epochs=40,                # Total training epochs
    checkpoint_epochs=1,      # Save checkpoint every N epochs
)
```

### Running Fine-tuning

To start the fine-tuning process, run:

```bash
python3 run.py --mode=train \
    --model_dir=/tmp/model_dir \
    --config=configs/config_det_finetune.py \
    --config.train.batch_size=32 \
    --config.train.epochs=20 \
    --config.optimization.learning_rate=3e-5
```

You can monitor training progress with TensorBoard:

```bash
tensorboard --logdir=/tmp/model_dir
```

### Evaluating the Fine-tuned Model

To evaluate your fine-tuned model:

```bash
python3 run.py --mode=eval \
    --model_dir=/tmp/model_dir \
    --config=configs/config_det_finetune.py \
    --config.dataset.coco_annotations_dir=/path/to/annotations \
    --config.eval.batch_size=40
```

Sources: [README.md:93-114](README.md:93-114), [configs/config_det_finetune.py:104-135](configs/config_det_finetune.py:104-135)

## Fine-tuning for Multi-task Models

Pix2Seq supports fine-tuning models on multiple tasks simultaneously, such as object detection, instance segmentation, keypoint detection, and captioning.

### Configuration for Multi-task Fine-tuning

The multi-task configuration is handled by `configs/config_multi_task.py`. You can select which tasks to fine-tune and which encoder architecture to use:

```bash
# Syntax: config_multi_task.py:task1@dataset1+task2@dataset2,encoder_variant
python3 run.py --config=configs/config_multi_task.py:object_detection@coco/2017_object_detection+instance_segmentation@coco/2017_instance_segmentation,vit-b --model_dir=/tmp/multitask_model
```

Task-specific configurations:

```python
# Instance segmentation parameters
instance_segmentation = D(
    vocab_id=11,
    max_instances_per_image=10,
    max_points_per_object=128,
    ensemble_num_samples=8,
    ensemble_threshold=0.5,
)

# Keypoint detection parameters
keypoint_detection = D(
    vocab_id=12,
    max_instances_per_image=1,
    max_points_per_object=17,
    points_score_weight=1.0,
    crop_to_bbox=True,
)

# Captioning parameters
captioning = D(
    vocab_id=13,
    max_seq_len=128,
    captions_per_image=5,
    input_seq_drop_rate=0.5,
)
```

### Multi-task Evaluation

To evaluate multi-task models:

```bash
# For object detection
python3 run.py --config=configs/config_multi_task.py:object_detection@coco/2017_object_detection,vit-b --model_dir=/tmp/eval_det --mode=eval

# For instance segmentation
python3 run.py --config=configs/config_multi_task.py:instance_segmentation@coco/2017_instance_segmentation,vit-b --model_dir=/tmp/eval_ins --mode=eval

# For keypoint detection
python3 run.py --config=configs/config_multi_task.py:keypoint_detection@coco/2017_keypoint_detection,vit-b --model_dir=/tmp/eval_key --mode=eval

# For captioning
python3 run.py --config=configs/config_multi_task.py:captioning@coco/2017_captioning,vit-b --model_dir=/tmp/eval_cap --mode=eval
```

Sources: [README.md:115-167](README.md:115-167), [configs/config_multi_task.py:43-156](configs/config_multi_task.py:43-156)

## Fine-tuning on Custom Datasets

To fine-tune Pix2Seq on your own dataset, you need to:

1. **Create a custom Dataset class** that extracts the required features and labels:

```python
class CustomDataset(Dataset):
    def extract(self, example, training):
        # Extract needed features & annotations into a flat dictionary
        features = {
            'image': tf.image.convert_image_dtype(example['image'], tf.float32),
            'image/id': example['id'],  # or any unique identifier
        }
        
        # Labels needed for object detection
        labels = {
            'label': example['objects']['label'] + 1,  # Note: 0 is reserved for padding
            'bbox': example['objects']['bbox'],
            'area': calculate_areas(example['objects']['bbox']),
            'is_crowd': tf.zeros_like(example['objects']['label'], tf.bool),
        }
        
        return features, labels
```

2. **Configure dataset parameters** in your configuration file:

```python
config.dataset = D(
    name='custom_dataset',
    train_file_pattern='/path/to/train/*.tfrecord',
    val_file_pattern='/path/to/val/*.tfrecord',
    train_num_examples=10000,  # Set to your dataset size
    eval_num_examples=1000,
    batch_duplicates=1,
    cache_dataset=True,
)
```

3. **Adjust task-specific parameters** if needed:

```python
config.task = D(
    name='object_detection',
    vocab_id=10,
    quantization_bins=1000,
    max_instances_per_image=100,  # Adjust based on your dataset
    max_instances_per_image_test=100,
)
```

4. **Fine-tune as usual** with your custom dataset configuration:

```bash
python3 run.py --mode=train \
    --model_dir=/tmp/custom_model_dir \
    --config=/path/to/custom_config.py \
    --config.train.batch_size=32 \
    --config.train.epochs=20
```

Sources: [colabs/pix2seq_finetuning_object_detection.ipynb:150-190](colabs/pix2seq_finetuning_object_detection.ipynb:150-190), [configs/dataset_configs.py:20-86](configs/dataset_configs.py:20-86)

## Advanced Fine-tuning Techniques

### Hyperparameter Tuning

Effective hyperparameter settings for fine-tuning:

| Hyperparameter | Typical Range | Notes |
|----------------|---------------|-------|
| Learning rate | 1e-5 to 5e-4 | Lower for larger models or smaller datasets |
| Batch size | 8 to 64 | Limited by GPU memory |
| Weight decay | 0.01 to 0.1 | Higher for larger models |
| Warmup epochs | 1 to 5 | Helps stabilize early training |
| Training epochs | 10 to 50 | Depends on dataset size |

### Transfer Learning Strategies

1. **Full Fine-tuning**:
   - Update all model parameters
   - Higher learning rate (e.g., 3e-5)
   - More epochs (20-40)

2. **Feature Extraction**:
   - Freeze encoder weights, only train decoder
   - Implementation requires code modification to freeze specific layers

3. **Progressive Fine-tuning**:
   - Start with smaller learning rate
   - Gradually increase training image size
   - Gradually unfreeze more layers

### Dealing with Common Issues

1. **Out of Memory Errors**:
   - Reduce batch size
   - Reduce image size
   - Use a smaller backbone (e.g., ResNet instead of ViT)

2. **Slow Training**:
   - Download checkpoints locally instead of reading from cloud
   - Use smaller image size for initial experiments

3. **NcclAllReduce Errors**:
   - Try a different `cross_device_ops` for `tf.distribute.MirroredStrategy` in utils.py

4. **Poor Convergence**:
   - Adjust learning rate
   - Increase warmup epochs
   - Ensure correct data preprocessing
   - Check for class imbalance issues

Sources: [README.md:89-90](README.md:89-90), [configs/config_det_finetune.py:104-126](configs/config_det_finetune.py:104-126)

## End-to-End Fine-tuning Example

Here's a complete example workflow for fine-tuning a Pix2Seq model on a custom dataset:

```mermaid
flowchart TD
    A["1. Install Requirements"] --> B["2. Prepare Custom Dataset"]
    B --> C["3. Create Dataset Class"]
    C --> D["4. Set Configuration Parameters"]
    D --> E["5. Run Fine-tuning"]
    E --> F["6. Monitor Training"]
    F --> G["7. Evaluate Fine-tuned Model"]
    
    subgraph DataPrep["Dataset Preparation"]
        B1["Format data as tfrecords"]
        B2["Define feature extraction"]
        B3["Set up data augmentation"]
    end
    
    subgraph ConfigSetup["Configuration Setup"]
        D1["Select pre-trained checkpoint"]
        D2["Set model architecture"]
        D3["Configure optimization params"]
        D4["Set task-specific params"]
    end
    
    subgraph ModelEval["Model Evaluation"]
        G1["Run evaluation script"]
        G2["Compute metrics"]
        G3["Visualize results"]
    end
    
    B --> DataPrep
    D --> ConfigSetup
    G --> ModelEval
```

## Conclusion

Fine-tuning Pix2Seq models provides a powerful way to adapt pre-trained models to new tasks or datasets. By following this guide, you should be able to:

1. Select an appropriate pre-trained model
2. Configure the fine-tuning parameters
3. Run the training process
4. Evaluate the resulting model

For specific task implementations and advanced techniques, you may need to refer to the source code and example notebooks provided in the repository.

Sources: [README.md:92-114](README.md:92-114), [colabs/pix2seq_finetuning_object_detection.ipynb](colabs/pix2seq_finetuning_object_detection.ipynb)

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [architectures/transformers.py](architectures/transformers.py)
- [models/ar_model.py](models/ar_model.py)

</details>



## Purpose and Scope

This page documents the core components that form the foundation of the Pix2Seq system. Pix2Seq is a framework that transforms computer vision tasks into sequence generation problems through an encoder-decoder architecture. The core components described here include the various encoder architectures, the autoregressive decoder, and their integration into complete models.

For information about specific task implementations (object detection, instance segmentation, etc.), see [Tasks](#3.2). For configuration details, see [Configuration System](#4).

## System Architecture Overview

Pix2Seq follows an encoder-decoder architecture where images are encoded into latent representations, and sequences are then autoregressively generated from these representations.

```mermaid
flowchart LR
    subgraph "Pix2Seq System"
        Image["Input Image"] --> Encoder["Image Encoder"]
        Encoder --> Latent["Latent Representation"]
        Latent --> Decoder["Autoregressive Decoder"]
        Decoder --> Sequence["Output Sequence"]
    end
```

The encoder processes an input image to create a latent representation, which is then passed to the decoder. The decoder generates a sequence of tokens representing the desired output (e.g., coordinates and class labels for object detection, mask points for instance segmentation, etc.).

Sources: [models/ar_model.py:96-134]()

## Encoder Implementations

Pix2Seq provides multiple encoder implementations to accommodate different requirements.

### Vision Transformer (ViT)

The VisionTransformer divides an image into patches, projects them into a token space, and processes them through transformer encoder layers.

```mermaid
flowchart TD
    subgraph "VisionTransformer"
        direction TB
        Image["Input Image"] --> StemConv["Stem Convolution\n(patch extraction)"]
        StemConv --> StemLN["Layer Normalization"]
        StemLN --> AddPosEmb["Add Positional Embeddings"]
        AddPosEmb --> AddCls["Add Class Token\n(optional)"]
        AddCls --> TransEncoder["Transformer Encoder\nLayers"]
        TransEncoder --> OutputLN["Output Layer Normalization"]
        OutputLN --> Output["Output Representations"]
    end
```

Key implementation details:
- Creates non-overlapping patches of size `patch_size × patch_size`
- Optional class token that can be prepended to the sequence
- Configurable number of layers, heads, and embedding dimensions
- Supports both learned and sinusoidal positional embeddings

Sources: [architectures/transformers.py:646-694]()

### ResNet Transformer

The ResNetTransformer uses a ResNet backbone for initial feature extraction, followed by transformer encoder layers.

```mermaid
flowchart TD
    subgraph "ResNetTransformer"
        direction TB
        Image["Input Image"] --> ResNet["ResNet Backbone"]
        ResNet --> Projection["Projection Layer"]
        Projection --> LayerNorm["Layer Normalization"]
        LayerNorm --> AddPosEmb["Add Positional Embeddings"]
        AddPosEmb --> AddCls["Add Class Token\n(optional)"]
        AddCls --> TransEncoder["Transformer Encoder\nLayers"]
        TransEncoder --> OutputLN["Output Layer Normalization"]
        OutputLN --> Output["Output Representations"]
    end
```

Key implementation details:
- Uses configurable ResNet variants (c3, c4, dc5) as the backbone
- Configurable depth, width multiplier, and SK ratio for the ResNet
- Projects ResNet features to the transformer dimension
- Same transformer architecture as the Vision Transformer after feature extraction

Sources: [architectures/transformers.py:697-760]()

### Feature Interaction Transformer (FIT)

The Feature Interaction Transformer (FIT) provides more flexible interaction between local and global features.

```mermaid
flowchart TD
    subgraph "FIT Architecture"
        direction TB
        Input["Input Features"] --> Stem["Stem Layer"]
        Stem --> XPos["Add X Positional\nEmbeddings"]
        XPos --> XNetwork["X Network\n(Local Processing)"]
        LatentPos["Latent Positional\nEmbeddings"] --> LatentTokens["Latent Tokens"]
        XNetwork --> L2X["Latent-to-X\nCross Attention"]
        LatentTokens --> L2X
        L2X --> LNetwork["L Network\n(Global Processing)"]
        LNetwork --> X2L["X-to-Latent\nCross Attention"]
        X2L --> XNetwork2["X Network\n(continued)"]
        XNetwork2 --> OutputLN["Output\nLayer Normalization"]
        OutputLN --> Output["Output\nRepresentations"]
    end
```

Key implementation details:
- Divides input into local groups and processes them in parallel
- Uses latent tokens to capture global interactions
- Interleaves local (X) and global (L) processing paths
- Configurable layer structure using a string format (e.g., "(2)4(2)" means 2 local layers, 4 global layers, 2 local layers)
- Supports various attention patterns including causal attention

Sources: [architectures/transformers.py:957-1097]()

## Transformer Layers

The core building blocks of the encoders and decoders are transformer layers.

### Transformer Encoder Layer

```mermaid
flowchart LR
    subgraph "TransformerEncoderLayer"
        direction LR
        Input["Input"] --> LN1["Layer\nNormalization"]
        LN1 --> MHA["Multi-Head\nSelf-Attention"]
        MHA --> Add1["Add & Dropout"]
        Input --> Add1
        Add1 --> LN2["Layer\nNormalization"]
        LN2 --> FFN["Feed-Forward\nNetwork"]
        FFN --> Add2["Add & Dropout"]
        Add1 --> Add2
        Add2 --> Output["Output"]
    end
```

Key implementation details:
- Multi-head self-attention mechanism
- Feed-forward network with GELU activation
- Residual connections and layer normalization
- Optional dropout for regularization

Sources: [architectures/transformers.py:445-481]()

### Transformer Decoder Layer

```mermaid
flowchart LR
    subgraph "TransformerDecoderLayer"
        direction LR
        Input["Input"] --> LN1["Layer\nNormalization"]
        LN1 --> SelfMHA["Self-Attention"]
        SelfMHA --> Add1["Add & Dropout"]
        Input --> Add1
        Add1 --> LN2["Layer\nNormalization"]
        LN2 --> CrossMHA["Cross-Attention"]
        EncoderOutput["Encoder\nOutput"] --> CrossMHA
        CrossMHA --> Add2["Add & Dropout"]
        Add1 --> Add2
        Add2 --> LN3["Layer\nNormalization"]
        LN3 --> FFN["Feed-Forward\nNetwork"]
        FFN --> Add3["Add & Dropout"]
        Add2 --> Add3
        Add3 --> Output["Output"]
    end
```

Key implementation details:
- Self-attention for attending to previous tokens
- Cross-attention for attending to encoder outputs
- Feed-forward network with GELU activation
- Residual connections and layer normalization
- Support for caching previous key/value pairs during autoregressive generation

Sources: [architectures/transformers.py:522-572]()

## Autoregressive Decoder

The AutoregressiveDecoder generates sequences one token at a time, conditioned on previous tokens and encoded image features.

```mermaid
flowchart TD
    subgraph "AutoregressiveDecoder"
        direction TB
        InputTokens["Input Tokens"] --> TokenEmb["Token Embedding"]
        TokenEmb --> PosEmb["Add Positional\nEmbeddings"]
        PosEmb --> TransDecoder["Transformer\nDecoder"]
        EncodedImage["Encoded Image\nFeatures"] --> TransDecoder
        TransDecoder --> OutputLN["Output\nLayer Normalization"]
        OutputLN --> Projection["Projection to\nVocabulary"]
        Projection --> Logits["Output Logits"]
    end
```

The decoder supports two modes of operation:

1. **Training Mode (Teacher Forcing)**:
   - The entire target sequence is provided as input
   - The model predicts each token given the previous tokens
   - Loss is computed based on the predictions and the target sequence

2. **Inference Mode**:
   - Starts with a prompt sequence
   - Autoregressively generates one token at a time
   - Supports temperature, top-k, and top-p sampling for controlling generation diversity

Sources: [architectures/transformers.py:763-939]()

## Main Model Implementation

The main model classes combine the encoder and decoder components into complete models.

### Encoder-AR-Decoder Model

```mermaid
classDiagram
    class Model {
        +encoder: Encoder
        +proj: Dense
        +proj_ln: LayerNormalization
        +decoder: AutoregressiveDecoder
        +call(images, seq, training): logits
        +infer(images, prompt_seq, encoded, ...): pred_seq, logits, encoded
        -_encode_images(images, training): encoded
        -_tile_vis_output(vis_output, seq): vis_output, seq
    }
```

The `Model` class is the primary implementation, integrating an encoder (either VisionTransformer or ResNetTransformer) with an AutoregressiveDecoder:

1. The encoder processes the input image to produce encoded features
2. A projection layer maps the encoder features to the decoder dimension
3. The decoder generates a sequence based on the encoded features
4. During inference, tokens are generated autoregressively

Key methods:
- `call`: Forward pass during training (using teacher forcing)
- `infer`: Generation during inference (autoregressive)
- `_encode_images`: Internal method to encode images using the selected encoder
- `_tile_vis_output`: Handles batching when multiple sequences are generated per image

Sources: [models/ar_model.py:32-176]()

### FIT-Encoder-AR-Decoder Model

The `ModelT` class is an alternative implementation that uses the FIT architecture as the encoder.

```mermaid
classDiagram
    class ModelT {
        +encoder: FIT
        +decoder: AutoregressiveDecoder
        +call(images, seq, training): logits
        +infer(images, prompt_seq, encoded, ...): pred_seq, logits, encoded
        -_encode_images(images, training): encoded
        -_tile_vis_output(vis_output, seq): vis_output, seq
    }
```

This implementation follows the same general structure as the base `Model` but uses the more sophisticated FIT architecture for encoding images.

Sources: [models/ar_model.py:227-286]()

## Training Mechanism

The `ARTrainer` class provides the training logic for Pix2Seq models.

```mermaid
classDiagram
    class ARTrainer {
        +_metrics: dictionary
        +compute_loss(preprocess_outputs): loss
        +train_step(examples, tasks, strategy): loss
    }
```

The training process:
1. Takes preprocessed outputs from the task (image, input sequence, target sequence, token weights)
2. Passes the image and input sequence to the model
3. Computes the loss by comparing the model's output logits to the target sequence
4. Updates model parameters through backpropagation
5. Tracks metrics such as loss and accuracy on non-padding tokens

Sources: [models/ar_model.py:179-224]()

## Data Flow During Inference

The following diagram illustrates the data flow through the Pix2Seq system during inference:

```mermaid
sequenceDiagram
    participant IMG as "Input Image"
    participant ENC as "Encoder"
    participant DEC as "Decoder"
    participant OUT as "Output Sequence"
    
    IMG->>ENC: Forward pass
    ENC->>DEC: Encoded features
    Note over DEC: Initialize with prompt sequence
    loop Token Generation
        DEC->>DEC: Generate next token
        DEC->>OUT: Add token to sequence
        alt End condition met
            OUT->>DEC: Stop generation
        else Continue
            OUT->>DEC: Continue generation
        end
    end
```

The inference process:
1. The input image is passed through the encoder to produce encoded features
2. The decoder starts with a prompt sequence (task-specific tokens)
3. The decoder autoregressively generates tokens one at a time
4. Each new token is conditioned on previously generated tokens and the encoded image features
5. Generation continues until a maximum sequence length is reached or a special end token is generated

Sources: [models/ar_model.py:135-176]()

## Integration with Tasks

The core components described here are task-agnostic and can be used for various computer vision tasks. The task-specific logic is implemented in separate task classes that:

1. Preprocess the data into appropriate sequences
2. Define the prompt sequences for inference
3. Interpret the generated sequences as task-specific outputs (bounding boxes, masks, keypoints, etc.)

This architecture allows Pix2Seq to handle multiple vision tasks with the same underlying model architecture, demonstrating the flexibility of the sequence generation approach.

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architectures/transformers.py](architectures/transformers.py)
- [models/ar_model.py](models/ar_model.py)

</details>



This page documents the core model architecture of Pix2Seq, explaining the encoder-decoder framework that enables the system to transform computer vision tasks into sequence generation problems. For details on specific task implementations that use this architecture, see [Tasks](#3.2).

## Core Architecture Overview

The Pix2Seq system is built on an encoder-decoder architecture that converts visual data into sequence predictions:

```mermaid
flowchart LR
    subgraph "Model Architecture"
        direction LR
        i["Input Image"] --> e["Encoder"]
        e --> p["Projection Layer"]
        p --> d["Autoregressive Decoder"]
        d --> o["Output Sequence"]
        ps["Prompt Sequence"] --> d
    end
```

The fundamental design consists of:

1. **Image Encoder**: Extracts features from input images using either Vision Transformer (ViT), ResNet-Transformer, or Feature Interaction Transformer (FIT)
2. **Projection Layer**: Maps the encoder output to the decoder input space
3. **Autoregressive Decoder**: Generates output sequences token by token

This architecture is implemented in the `Model` class which serves as the main model interface for all Pix2Seq tasks.

Sources: [models/ar_model.py:32-177]()

## Encoder Architectures

Pix2Seq supports multiple encoder architectures that can be selected via configuration:

```mermaid
classDiagram
    class Model {
        +encoder
        +decoder
        +proj
        +call(images, seq, training)
        +infer(images, prompt_seq, encoded)
    }
    
    Model o-- VisionTransformer : uses when resnet_variant="c1"
    Model o-- ResNetTransformer : uses when resnet_variant≠"c1"
    ModelT o-- FIT : uses
    
    class VisionTransformer {
        +patch_size
        +n_rows
        +n_cols
        +use_cls_token
        +transformer_encoder
        +call(images, training)
    }
    
    class ResNetTransformer {
        +resnet
        +n_rows
        +n_cols
        +use_cls_token
        +transformer_encoder
        +call(images, training)
    }
    
    class FIT {
        +x_network
        +l_network
        +call(x, y, training)
    }
```

### Vision Transformer (ViT)

A pure transformer-based encoder that:
1. Divides input images into fixed-size patches
2. Linearly projects patches to tokens
3. Adds positional embeddings
4. Optionally prepends a class token
5. Processes tokens through transformer layers

```mermaid
flowchart LR
    subgraph "VisionTransformer"
        direction TB
        img["Image"] --> patches["Patch Embedding"]
        patches --> pos["Add Position Embedding"]
        pos --> cls["Add Class Token (Optional)"]
        cls --> tr["Transformer Encoder"]
        tr --> out["Output Features"]
    end
```

Sources: [architectures/transformers.py:646-694]()

### ResNet Transformer

Combines ResNet CNN backbone with transformer layers to:
1. Extract features using ResNet
2. Project features to transformer dimension
3. Add positional embeddings
4. Optionally prepend a class token
5. Process through transformer layers

```mermaid
flowchart LR
    subgraph "ResNetTransformer"
        direction TB
        img["Image"] --> resnet["ResNet Backbone"]
        resnet --> proj["Projection Layer"]
        proj --> pos["Add Position Embedding"]
        pos --> cls["Add Class Token (Optional)"]
        cls --> tr["Transformer Encoder"]
        tr --> out["Output Features"]
    end
```

Sources: [architectures/transformers.py:697-760]()

### Feature Interaction Transformer (FIT)

A more advanced encoder that processes images as glimpses and enables both local and global interactions:
1. Divides image into glimpses
2. Processes each glimpse with local attention
3. Introduces latent tokens for global interaction
4. Enables cross-attention between local and global representations

```mermaid
flowchart TB
    subgraph "FIT"
        direction TB
        img["Image"] --> glimpses["Image Glimpses & Tokens"]
        glimpses --> xnet["x_network (Local Processing)"]
        xnet --> x2l["x2l Cross-Attention"]
        x2l --> lnet["l_network (Global Processing)"]
        lnet --> l2x["l2x Cross-Attention"]
        l2x --> final["Final Representations"]
    end
```

Sources: [architectures/transformers.py:957-1097](), [models/ar_model.py:227-286]()

## Decoder Architecture

The Pix2Seq system uses an autoregressive decoder to generate output sequences:

```mermaid
flowchart TB
    subgraph "AutoregressiveDecoder"
        direction TB
        enc["Encoded Image Features"] --> catt["Cross-Attention"]
        tokemb["Token Embeddings"] --> pemb["Add Position Embeddings"]
        pemb --> satt["Self-Attention with Causal Mask"]
        satt --> catt
        catt --> ff["Feed-Forward Network"]
        ff --> ln["Layer Normalization"]
        ln --> proj["Linear Projection to Vocab"]
        proj --> out["Output Logits"]
    end
```

Key features:
1. **Token Embedding**: Maps input tokens to vectors
2. **Positional Encoding**: Adds position information
3. **Causal Self-Attention**: Ensures decoder can only attend to past tokens
4. **Cross-Attention**: Attends to encoder outputs
5. **Feed-Forward Network**: Processes attention outputs
6. **Output Projection**: Maps to vocabulary size for token prediction

The decoder operates in two modes:
- **Training**: Uses teacher forcing with visible target tokens
- **Inference**: Autoregressive generation with previously predicted tokens

Sources: [architectures/transformers.py:763-939]()

## Model Implementation

The main model implementation combines the encoder and decoder components:

### Standard Model

The standard model uses either VisionTransformer or ResNetTransformer and is implemented in the `Model` class:

```mermaid
flowchart TB
    subgraph "Model Class Flow"
        direction TB
        img["images"] --> encode["_encode_images()"]
        encode --> tile["_tile_vis_output()"]
        seq["input_seq"] --> tile
        tile --> decoder["decoder.call() / decoder.infer()"]
        decoder --> logits["Output Logits"]
    end
```

Key methods:
- `_encode_images()`: Processes images through encoder and projection
- `_tile_vis_output()`: Handles batch reshaping for multiple sequences per image
- `call()`: Training forward pass
- `infer()`: Inference with autoregressive generation

Sources: [models/ar_model.py:32-177]()

### FIT-based Model

An alternative model using FIT encoder is implemented in the `ModelT` class:

```mermaid
flowchart TB
    subgraph "ModelT Class"
        direction TB
        img["images"] --> glimpse["images2glimpses2tokens()"]
        glimpse --> fit["FIT Encoder"]
        fit --> reshape["Reshape Encoded Features"]
        reshape --> decoder["AutoregressiveDecoder"]
        decoder --> logits["Output Logits"]
    end
```

This variant:
1. Divides images into glimpses
2. Processes glimpses through the FIT encoder
3. Extracts latent representations
4. Feeds to the autoregressive decoder

Sources: [models/ar_model.py:227-288]()

## Training Framework

The model training is implemented in the `ARTrainer` class:

```mermaid
flowchart TB
    subgraph "ARTrainer"
        direction TB
        inputs["image, input_seq, target_seq, token_weights"] --> model["Model Forward Pass"]
        model --> logits["Logits"]
        logits --> loss["Loss Calculation"]
        target_seq --> loss
        token_weights --> loss
        loss --> metrics["Update Metrics"]
    end
```

Training specifics:
1. Computes loss based on model outputs and target sequences
2. Supports token weighting for handling padding and special tokens
3. Tracks specialized metrics like non-padding accuracy
4. Uses teacher forcing for sequence prediction

Sources: [models/ar_model.py:179-226]()

## Configuration Options

Key configuration parameters for the model architecture:

| Parameter | Description | Impact |
|-----------|-------------|--------|
| `resnet_variant` | Choice of encoder backbone | Determines encoder type (ViT if "c1", otherwise ResNet) |
| `patch_size` | Size of image patches | Affects granularity of visual processing |
| `num_encoder_layers` | Depth of encoder | Controls encoder capacity |
| `num_decoder_layers` | Depth of decoder | Controls decoder capacity |
| `dim_att` | Encoder attention dimension | Encoder representation size |
| `dim_att_dec` | Decoder attention dimension | Decoder representation size |
| `num_heads` | Number of attention heads | Affects attention capacity |
| `pos_encoding` | Position encoding type | Can be "learned" or "sin_cos" |
| `dec_proj_mode` | Projection mode | How encoder features are mapped to decoder space |
| `vocab_size` | Size of token vocabulary | Determines output space granularity |
| `max_seq_len` | Maximum sequence length | Limits maximum sequence size |

Sources: [models/ar_model.py:36-78]()

## Architecture Flow During Inference

The complete architecture flow during inference:

```mermaid
sequenceDiagram
    participant I as "Input Image"
    participant E as "Encoder"
    participant P as "Projection Layer"
    participant D as "Decoder"
    participant O as "Output Sequence"
    
    I->>E: Image features
    E->>P: Encoded representation
    P->>D: Projected features
    
    Note over D: Autoregressive Generation
    loop For each token position
        D->>D: Generate next token
    end
    
    D->>O: Predicted sequence
```

This shows how an input image is transformed through the encoder-decoder architecture to produce the final output sequence, with the decoder operating autoregressively to generate tokens one at a time.

Sources: [models/ar_model.py:135-176](), [architectures/transformers.py:827-939]()

---

# Page: Transformer Encoders and Decoders

# Transformer Encoders and Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [architectures/transformers.py](architectures/transformers.py)

</details>



This document describes the transformer encoder and decoder components within the Pix2Seq framework. These architectural elements form the backbone of the system's ability to convert visual information into sequences and process them. For information about the specialized Feature Interaction Transformer (FIT) architecture, see [FIT Architecture](#3.1.2).

## Introduction

Pix2Seq frames computer vision tasks as sequence generation problems. It relies on transformer encoders to extract features from images and transformer decoders to generate sequences representing task outputs (such as coordinates, class labels, or text). This unified approach enables a single architectural framework to handle multiple vision tasks.

The transformer architectures in Pix2Seq consist of:
- **Transformer encoders** that process input images into feature representations
- **Transformer decoders** that convert these features into task-specific output sequences

Sources: [architectures/transformers.py:483-519](), [architectures/transformers.py:595-643]()

## Transformer Encoder

The `TransformerEncoder` class implements a stack of encoder layers that process input embeddings. It accepts inputs of shape `(batch_size, sequence_length, dimension)` and produces outputs of the same shape.

```mermaid
flowchart TD
    subgraph "TransformerEncoder"
        Input["Input\n(batch, seq_len, dim)"] --> Layer1["TransformerEncoderLayer 1"]
        Layer1 --> Layer2["TransformerEncoderLayer 2"]
        Layer2 --> LayerDots["..."]
        LayerDots --> LayerN["TransformerEncoderLayer N"]
        LayerN --> Output["Output\n(batch, seq_len, dim)"]
    end
```

### TransformerEncoderLayer

Each `TransformerEncoderLayer` consists of:
- A multi-head self-attention mechanism
- Layer normalization
- A feed-forward network (MLP)
- Residual connections with optional DropPath

```mermaid
flowchart LR
    subgraph "TransformerEncoderLayer"
        Input["Input"] --> LN1["Layer Norm"]
        LN1 --> MHA["Multi-Head\nSelf-Attention"]
        MHA --> Add1(("+"))
        Input --> Add1
        Add1 --> MLP["MLP\n(FeedForwardLayer)"]
        Add1 --> Add2(("+"))
        MLP --> Drop["DropPath"]
        Drop --> Add2
        Add2 --> Output["Output"]
    end
```

Key parameters:
- `num_layers`: Number of encoder layers
- `dim`: Feature dimension
- `mlp_ratio`: Ratio for MLP hidden dimension
- `num_heads`: Number of attention heads
- `self_attention`: Whether to use self-attention (can be disabled)

Sources: [architectures/transformers.py:445-480](), [architectures/transformers.py:483-519]()

## Transformer Decoder

The `TransformerDecoder` class implements a stack of decoder layers that process input embeddings with cross-attention to encoder outputs. It is designed for sequence generation tasks, supporting both training and inference modes.

```mermaid
flowchart TD
    subgraph "TransformerDecoder"
        Input["Input\n(batch, seq_len, dim)"] --> Layer1["TransformerDecoderLayer 1"]
        EncInput["Encoder Output\n(batch, enc_len, dim)"] --> Layer1
        Layer1 --> Layer2["TransformerDecoderLayer 2"]
        EncInput --> Layer2
        Layer2 --> LayerDots["..."]
        LayerDots --> LayerN["TransformerDecoderLayer N"]
        EncInput --> LayerN
        LayerN --> Output["Output\n(batch, seq_len, dim)"]
        Layer1 --> Cache1["Cache 1"]
        Layer2 --> Cache2["Cache 2"] 
        LayerN --> CacheN["Cache N"]
        
        subgraph "Caches for Autoregressive Decoding"
            Cache1
            Cache2
            CacheN
        end
    end
```

### TransformerDecoderLayer

Each `TransformerDecoderLayer` consists of:
- A masked multi-head self-attention mechanism
- Cross-attention to encoder outputs
- Layer normalization
- A feed-forward network (MLP)
- Residual connections with optional DropPath

```mermaid
flowchart LR
    subgraph "TransformerDecoderLayer"
        Input["Input"] --> LN1["Layer Norm"]
        LN1 --> SelfMHA["Self-Attention\n(masked)"]
        SelfMHA --> Add1(("+"))
        Input --> Add1
        
        Add1 --> LN2["Layer Norm"]
        Enc["Encoder Output"] --> EncLN["Layer Norm"]
        LN2 --> CrossMHA["Cross-Attention"]
        EncLN --> CrossMHA
        CrossMHA --> Add2(("+"))
        Add1 --> Add2
        
        Add2 --> MLP["MLP"]
        Add2 --> Add3(("+"))
        MLP --> Drop["DropPath"]
        Drop --> Add3
        Add3 --> Output["Output"]
    end
```

Key parameters:
- `num_layers`: Number of decoder layers
- `dim`: Feature dimension
- `mlp_ratio`: Ratio for MLP hidden dimension
- `num_heads`: Number of attention heads
- `self_attention`: Enable/disable self-attention
- `cross_attention`: Enable/disable cross-attention
- `use_mlp`: Enable/disable MLP

Sources: [architectures/transformers.py:522-592](), [architectures/transformers.py:595-643]()

## Specialized Transformer Implementations

The Pix2Seq framework includes several specialized transformer implementations for different use cases:

### VisionTransformer

The `VisionTransformer` class adapts the transformer encoder architecture for image processing by:
1. Converting image patches to tokens using a convolutional stem
2. Adding positional embeddings
3. Optionally adding a class token
4. Processing through transformer encoder layers

```mermaid
flowchart TD
    subgraph "VisionTransformer"
        Image["Input Image\n(batch, height, width, channels)"] --> ConvStem["Conv2D\n(patch embedding)"]
        ConvStem --> Reshape["Reshape to\nsequence"]
        Reshape --> AddPos["Add Positional\nEmbedding"]
        
        AddPos --> ClassToken{"Use class\ntoken?"}
        ClassToken -->|Yes| AddClass["Add class token"]
        ClassToken -->|No| SkipClass["Skip class token"]
        
        AddClass --> Encoder["TransformerEncoder"]
        SkipClass --> Encoder
        
        Encoder --> LN["Layer Norm"]
        LN --> Output["Output\n(batch, seq_len, dim)"]
    end
```

Sources: [architectures/transformers.py:646-694]()

### ResNetTransformer

The `ResNetTransformer` combines a ResNet backbone with a transformer encoder:
1. Extracts features using ResNet
2. Projects features to transformer dimension
3. Adds positional embeddings
4. Optionally adds a class token
5. Processes through transformer encoder layers

```mermaid
flowchart TD
    subgraph "ResNetTransformer"
        Image["Input Image\n(batch, height, width, channels)"] --> ResNet["ResNet\nBackbone"]
        ResNet --> Features["Feature Map"]
        Features --> Reshape["Reshape to\nsequence"]
        Reshape --> Project["Projection Layer"]
        Project --> LN1["Layer Norm"]
        LN1 --> AddPos["Add Positional\nEmbedding"]
        
        AddPos --> ClassToken{"Use class\ntoken?"}
        ClassToken -->|Yes| AddClass["Add class token"]
        ClassToken -->|No| SkipClass["Skip class token"]
        
        AddClass --> Encoder["TransformerEncoder"]
        SkipClass --> Encoder
        
        Encoder --> LN2["Layer Norm"]
        LN2 --> Output["Output\n(batch, seq_len, dim)"]
    end
```

Sources: [architectures/transformers.py:697-760]()

### AutoregressiveDecoder

The `AutoregressiveDecoder` implements an autoregressive transformer decoder for sequence generation:
1. Embeds input tokens
2. Adds positional embeddings
3. Processes through transformer decoder layers with cross-attention to encoder outputs
4. Projects outputs to vocabulary logits

```mermaid
flowchart LR
    subgraph "AutoregressiveDecoder"
        Tokens["Input Tokens\n(batch, seq_len)"] --> Embed["Token\nEmbedding"]
        Embed --> AddPos["Add Positional\nEmbedding"]
        AddPos --> Mask["Create Causal\nAttention Mask"]
        
        Encoded["Encoded Features\n(from encoder)"] --> Decoder["TransformerDecoder"]
        Mask --> Decoder
        AddPos --> Decoder
        
        Decoder --> LN["Layer Norm"]
        LN --> Project["Project to\nVocabulary"]
        Project --> Output["Output Logits\n(batch, seq_len, vocab_size)"]
    end
```

The `AutoregressiveDecoder` supports two modes:
- **Training**: Teacher-forced prediction with all tokens processed in parallel
- **Inference**: Autoregressive generation with caching for efficiency

The inference mode implements an efficient autoregressive generation loop that builds the output sequence token by token, with support for various sampling strategies (temperature, top-k, top-p sampling).

Sources: [architectures/transformers.py:763-939]()

## Integration with Pix2Seq Architecture

The transformer encoders and decoders are central to the Pix2Seq architecture, converting vision tasks into sequence generation problems:

```mermaid
flowchart TD
    subgraph "Pix2Seq Data Flow"
        Image["Input Image"] --> Encoder["Image Encoder\n(VisionTransformer or\nResNetTransformer)"]
        Encoder --> Features["Image Features"]
        
        Features --> Decoder["Autoregressive Decoder"]
        Prompt["Task-specific\nPrompt"] -->|Optional| Decoder
        
        Decoder --> SeqOutput["Output Sequence"]
        SeqOutput --> TaskProcessor["Task-specific\nProcessing"]
        TaskProcessor --> FinalOutput["Final Output\n(bboxes, masks, keypoints, text)"]
    end
```

During training, the system:
1. Encodes the input image into a feature representation
2. Processes the target sequence with the autoregressive decoder using teacher forcing
3. Computes loss based on predicted vs. target tokens

During inference, the system:
1. Encodes the input image into a feature representation
2. Generates the output sequence token by token using autoregressive decoding
3. Post-processes the sequence into task-specific outputs

The transformer architecture's flexibility is a key strength of Pix2Seq, allowing different vision tasks to be handled within the same sequence generation framework.

Sources: [architectures/transformers.py:763-939](), [architectures/transformers.py:646-694](), [architectures/transformers.py:697-760]()

## Core Implementation Components

The implementation includes several utility functions and modules that support the transformer encoders and decoders:

| Component | Purpose |
| --- | --- |
| `positional_encoding` | Creates sinusoidal position embeddings |
| `get_ar_mask` | Creates an autoregressive (causal) attention mask |
| `MLP` | Implements multi-layer perceptron for feed-forward networks |
| `FeedForwardLayer` | Implements a single feed-forward layer with GELU activation |
| `DropPath` | Implements stochastic depth for regularization |
| `top_logits` | Implements top-k and top-p filtering for sampling |
| `sample_categorical` | Samples from logits with temperature, top-k, and top-p |

Sources: [architectures/transformers.py:26-106](), [architectures/transformers.py:220-331](), [architectures/transformers.py:346-443]()

## Usage in Model Classes

The transformer encoders and decoders are used by the main model class to implement the complete Pix2Seq architecture. The model typically:

1. Encodes input images using a `VisionTransformer` or `ResNetTransformer`
2. Processes token sequences using an `AutoregressiveDecoder`
3. Generates output sequences for various vision tasks

This unified approach allows Pix2Seq to handle diverse tasks like object detection, instance segmentation, keypoint detection, and image captioning with a consistent architecture.

Sources: [architectures/transformers.py:763-939]()

---

# Page: FIT Architecture

# FIT Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [architectures/transformers.py](architectures/transformers.py)

</details>



## Introduction and Purpose

This document describes the Feature Interaction Transformer (FIT) architecture, which is a specialized transformer architecture designed for efficient modeling of feature interactions in vision tasks. FIT can function as an encoder, a diffusion decoder, or an autoregressive decoder within the Pix2Seq framework. This page focuses on the core architecture, its variants, and implementation details.

FIT was introduced in the paper [FIT: Far-reaching Interleaved Transformers](https://arxiv.org/abs/2305.12689) and has been implemented as part of the Pix2Seq codebase. For information about other transformer architectures in the system, see [Transformer Encoders and Decoders](#3.1.1).

Sources: [README.md:13-15]()

## Core Architecture Overview

FIT introduces a unique approach to transformer architecture by separating processing into two parallel networks that interact with each other:

1. **Data Network** (x_network): Processes the input data features directly
2. **Latent Network** (l_network): Maintains a set of latent tokens that interact with the data features

These networks communicate through cross-attention mechanisms, allowing for efficient modeling of complex interactions while maintaining a more manageable computational complexity compared to full attention mechanisms.

```mermaid
flowchart TD
    subgraph "FIT Architecture"
        Input["Input Data\n(b, t, n, c)"] --> DataEmbed["Data Embedding + Position Encoding"]
        LatentInit["Latent Token Initialization\n(b, t, m, d)"]
        
        DataEmbed --> XNetwork["X Network\n(Transformer Encoder)"]
        LatentInit --> LNetwork["L Network\n(Transformer Encoder)"]
        
        XNetwork <-- "X2L Cross-Attention" --> LNetwork
        LNetwork <-- "L2X Cross-Attention" --> XNetwork
        
        XNetwork --> OutputX["X Output\n(b, t, n, d)"]
        LNetwork --> OutputL["Latent Output\n(b, t, m, d)"]
    end
```

Sources: [architectures/transformers.py:957-1097]()

## Layer Configuration Format

FIT uses a unique string format for specifying the layer structure of the model. The format follows the pattern:

```
(local-layers)global-layers(local-layers)global-layers...
```

Where:
- **local-layers**: Number of layers in the data network (x_network)
- **global-layers**: Number of layers in the latent network (l_network)

For example:
- `(2)4(2)` indicates 2 local layers, followed by 4 global layers, followed by 2 local layers
- `(3)6` indicates 3 local layers followed by 6 global layers

The layer configuration is parsed by the `get_layer_config` function which converts the string into a list of tuples.

```mermaid
graph TD
    subgraph "Layer Configuration Example: (2)4(2)"
        XL1["X Layer 1"] --> XL2["X Layer 2"]
        XL2 --> X2L1["X2L Cross-Attention"]
        
        X2L1 --> LL1["L Layer 1"]
        LL1 --> LL2["L Layer 2"]
        LL2 --> LL3["L Layer 3"]
        LL3 --> LL4["L Layer 4"]
        
        LL4 --> L2X1["L2X Cross-Attention"]
        L2X1 --> XL3["X Layer 3"]
        XL3 --> XL4["X Layer 4"]
    end
```

Sources: [architectures/transformers.py:942-954](), [architectures/transformers.py:984-990]()

## FIT Class Implementation

The core `FIT` class processes input data through a series of data and latent transformer layers with cross-attention between them.

### Parameters

| Parameter | Description |
|-----------|-------------|
| `layers` | String specifying the layer configuration |
| `x_size` | Size of input data sequences |
| `num_groups` | Number of groups to divide the input data into |
| `latents_per_group` | Number of latent tokens per group |
| `x_dim` | Dimension of data tokens |
| `latent_dim` | Dimension of latent tokens |
| `x_num_heads` | Number of attention heads in data network |
| `latent_num_heads` | Number of attention heads in latent network |
| `mlp_ratio` | Ratio of MLP hidden dimension to token dimension |
| `mask` | Masking strategy ('none' or 'causal') |

Sources: [architectures/transformers.py:959-975]()

### Internal Components

The FIT architecture consists of several key internal components:

1. **Stem Layers**: Convert input features to the working dimension
   - `stem` and `stem_ln`: Process data inputs
   - `stem_y` and `stem_y_ln`: Process optional conditioning inputs

2. **Positional Embeddings**:
   - `x_pos_emb`: Position embeddings for data tokens
   - `latent_pos_emb`: Position embeddings for latent tokens

3. **Network Layers**:
   - `x_network`: Transformer encoder layers for data
   - `l_network`: Transformer encoder layers for latents
   - `x2l_cross_attn`: Cross-attention from data to latents
   - `l2x_cross_attn`: Cross-attention from latents to data

4. **Output Normalization**:
   - `x_output_ln`: Layer normalization for data output
   - `l_output_ln`: Layer normalization for latent output

```mermaid
classDiagram
    class FIT {
        +layers: str
        +x_size: int
        +num_groups: int
        +latents_per_group: int
        +x_dim: int
        +latent_dim: int
        +x_num_heads: int
        +latent_num_heads: int
        +mlp_ratio: float
        +mask: tensor
        +stem: Dense
        +stem_ln: LayerNormalization
        +x_pos_emb: tensor
        +latent_pos_emb: tensor
        +x_network: dict[TransformerEncoder]
        +l_network: dict[TransformerEncoder]
        +x2l_cross_attn: dict[TransformerDecoderLayer]
        +l2x_cross_attn: dict[TransformerDecoderLayer]
        +x_output_ln: LayerNormalization
        +l_output_ln: LayerNormalization
        +call(x, y, training): tuple
    }
```

Sources: [architectures/transformers.py:991-1067]()

### Data Flow

The data flow through the FIT architecture follows these steps:

1. Input tensor `x` of shape `[batch_size, num_groups, tokens_per_group, channels]` is processed through the stem layers
2. Position embeddings are added to both data and latent tokens
3. For each layer configuration:
   - Process data through x_network
   - If global layers > 0:
     - Apply cross-attention from latents to data
     - Reshape latents and process through l_network
     - If not the last layer block, apply cross-attention from data to latents
4. Output normalized data and latent representations

```mermaid
sequenceDiagram
    participant Input as "Input Data (x)"
    participant Stem as "Stem Layers"
    participant PosEmb as "Position Embeddings"
    participant XNet as "X Network"
    participant L2X as "L2X Cross-Attention"
    participant LNet as "L Network"
    participant X2L as "X2L Cross-Attention"
    participant Output as "Output Layers"
    
    Input->>Stem: Raw data
    Stem->>PosEmb: Processed features
    PosEmb->>XNet: Positional data
    XNet->>L2X: Processed data features
    L2X->>LNet: Updated latent features
    LNet->>X2L: Processed latent features
    X2L->>XNet: Update data features
    XNet->>Output: Final features
```

Sources: [architectures/transformers.py:1069-1097]()

## FIT Variants

### FITDenoiser

`FITDenoiser` extends the FIT architecture for use in diffusion models. It adds time embedding and conditioning features specifically designed for the denoising process.

Key differences from the base FIT:
- Includes time embedding for diffusion timesteps
- Supports self-conditioning via the `self_cond` parameter
- Incorporates conditioning projection layers
- Produces output appropriate for denoising tasks

```mermaid
flowchart TD
    subgraph "FITDenoiser Architecture"
        Input["Input (Noisy Data)"] --> Stem["Stem Layer"]
        Time["Time Step"] --> TimeEmb["Time Embedding"]
        Cond["Conditioning"] --> CondProj["Conditioning Projection"]
        
        Stem --> XNet["X Network"]
        TimeEmb --> LNet["L Network"]
        CondProj --> LNet
        
        XNet <-- "Cross-Attention" --> LNet
        
        XNet --> Output["Denoised Output"]
    end
```

Sources: [architectures/transformers.py:1100-1298]()

### FITAR (FIT Autoregressive)

`FITAR` adapts the FIT architecture specifically for autoregressive sequence generation. It implements token embedding, causal masking, and other features needed for autoregressive modeling.

Key features:
- Uses autoregressive masking for both data and latent networks
- Incorporates token embeddings for vocabulary items
- Implements shifting operations for proper autoregressive conditioning
- Outputs logits for next-token prediction

```mermaid
flowchart TD
    subgraph "FITAR Architecture"
        Input["Token Ids"] --> TokenEmb["Token Embedding"]
        TokenEmb --> XNet["X Network (AR)"]
        LatentInit["Latent Initialization"] --> L2X["L2X Cross-Attention"]
        
        XNet --> L2X
        L2X --> LNet["L Network (AR)"]
        LNet --> X2L["X2L Cross-Attention"]
        X2L --> XNet
        
        XNet --> XOutput["X Output"]
        XOutput --> Logits["Output Logits"]
    end
```

Sources: [architectures/transformers.py:1335-1492]()

## Implementation Details

### Cross-Attention Mechanism

The cross-attention mechanism is at the heart of FIT's ability to model complex interactions. It uses `TransformerDecoderLayer` with only the cross-attention component enabled (self-attention and MLP are disabled) to efficiently transfer information between the data and latent networks.

For each layer block:
1. Data tokens are processed through the x_network
2. Latent tokens attend to data via l2x_cross_attention
3. Latent tokens are processed through the l_network
4. Data tokens attend to latents via x2l_cross_attention (if not the final block)

This bidirectional communication allows the model to capture complex dependencies while maintaining computational efficiency.

Sources: [architectures/transformers.py:1017-1063]()

### Positional Encodings

FIT supports multiple types of positional encodings:
- `learned`: Learnable position embeddings
- `sin_cos`: Sinusoidal position encodings
- `sin_cos2d`: 2D sinusoidal position encodings (for spatial data)

These are applied to both data and latent tokens to provide positional information. The implementation allows for flexible configuration of positional encoding types for both data and latent parts of the network.

```mermaid
graph TD
    subgraph "Positional Encoding Options"
        LearnedPE["Learned\n(Trainable Parameters)"]
        SinCosPE["Sin/Cos\n(Fixed Fourier Features)"]
        SinCos2DPE["Sin/Cos 2D\n(Spatial Fourier Features)"]
        
        Config["Configuration Parameter"] --> LearnedPE
        Config --> SinCosPE
        Config --> SinCos2DPE
    end
```

Sources: [architectures/transformers.py:1001-1011]()

### Tensor Reshaping

FIT makes extensive use of tensor reshaping to efficiently handle grouped data and latent tokens. The `einops.rearrange` function is used to transform tensor shapes at various points in the architecture:

1. Reshaping to process groups in parallel: `b t m d -> (b t) m d`
2. Reshaping to process groups globally: `(b t) m d -> b (t m) d`
3. Reshaping back to the grouped format: `b (t m) d -> b t m d`

This reshaping enables efficient processing while maintaining the hierarchical structure of the data.

Sources: [architectures/transformers.py:1080-1097]()

## Integration with Pix2Seq

FIT integrates with the Pix2Seq system as a modular architecture that can serve multiple roles:

1. As an encoder, replacing traditional Vision Transformers (ViT) or ResNet-based encoders
2. As a diffusion decoder for generative tasks
3. As an autoregressive decoder for sequence generation tasks

The system provides flexibility to choose the appropriate variant based on the task requirements.

```mermaid
flowchart TD
    subgraph "FIT in Pix2Seq System"
        Input["Input Image"] --> Choice{"Architecture Choice"}
        
        Choice -->|"Encoder"| FITEnc["FIT Encoder"]
        Choice -->|"Diffusion"| FITDiff["FITDenoiser"]
        Choice -->|"Autoregressive"| FITAR["FITAR"]
        
        FITEnc --> Features["Image Features"]
        Features --> Decoder["Autoregressive Decoder"]
        Decoder --> Output["Task Output\n(Boxes, Masks, etc.)"]
        
        FITDiff --> DiffOutput["Generated Image"]
        FITAR --> AROutput["Generated Sequence"]
    end
```

Sources: [README.md:15](), [README.md:19-21]()

## References

FIT was introduced in the paper "FIT: Far-reaching Interleaved Transformers" by Chen and Li (2023). The official implementation in the Pix2Seq codebase allows for using FIT in various vision tasks leveraging the sequence generation framework.

Sources: [README.md:236-244]()

---

# Page: Tasks

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tasks/object_detection.py](tasks/object_detection.py)

</details>



## Overview

The Pix2Seq framework transforms various computer vision tasks into sequence generation problems, making it possible to handle multiple vision tasks under a unified sequence interface. This page describes the task system in Pix2Seq, including the common task structure and the specific task implementations available in the framework.

For information about how these tasks fit into the overall model architecture, see [Model Architecture](#3.1).

## Task System Design

The Pix2Seq task system is designed around a common interface that standardizes how different computer vision tasks are processed as sequence generation problems. Each task follows a similar processing pipeline but with task-specific implementations.

```mermaid
classDiagram
    class Task {
        +__init__(config)
        +preprocess_single(dataset, batch_duplicates, training)
        +preprocess_batched(batched_examples, training)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(batched_examples, pred_seq, logits)
        +postprocess_cpu(outputs, train_step, eval_step, training)
        +evaluate(summary_writer, step, eval_tag)
        +compute_scalar_metrics(step)
        +reset_metrics()
    }
    
    class TaskObjectDetection {
        +preprocess_single(dataset, batch_duplicates, training)
        +preprocess_batched(batched_examples, training)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(batched_examples, pred_seq, logits)
        +postprocess_cpu(outputs, train_step, eval_step, training)
    }
    
    class TaskInstanceSegmentation {
        +preprocess_single(dataset, batch_duplicates, training)
        +preprocess_batched(batched_examples, training)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(batched_examples, pred_seq, logits)
        +postprocess_cpu(outputs, train_step, eval_step, training)
    }
    
    class TaskKeypointDetection {
        +preprocess_single(dataset, batch_duplicates, training)
        +preprocess_batched(batched_examples, training)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(batched_examples, pred_seq, logits)
        +postprocess_cpu(outputs, train_step, eval_step, training)
    }
    
    class TaskCaptioning {
        +preprocess_single(dataset, batch_duplicates, training)
        +preprocess_batched(batched_examples, training)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(batched_examples, pred_seq, logits)
        +postprocess_cpu(outputs, train_step, eval_step, training)
    }
    
    Task <|-- TaskObjectDetection
    Task <|-- TaskInstanceSegmentation
    Task <|-- TaskKeypointDetection
    Task <|-- TaskCaptioning
```

Sources: [tasks/object_detection.py:35-325]()

## Task Registry and Initialization

Tasks in Pix2Seq are registered with a central TaskRegistry, which allows tasks to be instantiated based on their name in the configuration. This design enables flexible task selection and configuration.

```mermaid
flowchart TD
    subgraph "Task Registration and Initialization"
        TaskConfig["Task Configuration"] --> TaskRegistry["TaskRegistry.lookup()"]
        TaskRegistry --> TaskInstance["Task Instance"]
        TaskInstance --> TaskMethods["Task Methods\n(preprocess, infer, etc.)"]
    end
    
    subgraph "Task Integration"
        Dataset["Dataset"] --> PreprocessSingle["preprocess_single()"]
        PreprocessSingle --> PreprocessBatched["preprocess_batched()"]
        PreprocessBatched --> |"images, input_seq,\ntarget_seq, token_weights"| Training["Training Loop"]
        PreprocessBatched --> |"images, response_seq,\nexamples"| Inference["Inference Loop"]
        Inference --> |"examples, pred_seq, logits"| PostprocessTPU["postprocess_tpu()"]
        PostprocessTPU --> PostprocessCPU["postprocess_cpu()"]
        PostprocessCPU --> Evaluate["evaluate()"]
    end
```

Sources: [tasks/object_detection.py:35-36]()

## Common Task Interface

All task implementations in Pix2Seq inherit from a base `Task` class and implement the following key methods:

| Method | Purpose |
|--------|---------|
| `preprocess_single` | Pre-processes individual examples in the dataset, including image augmentation and label processing |
| `preprocess_batched` | Pre-processes batched examples, including quantization and sequence creation |
| `infer` | Performs inference using the model with the preprocessed outputs |
| `postprocess_tpu` | Organizes results after inference on TPU/GPU |
| `postprocess_cpu` | Handles CPU post-processing of outputs, such as computing metrics and logging visualizations |
| `evaluate` | Evaluates results after multiple inference steps |
| `compute_scalar_metrics` | Computes and returns scalar metrics for logging |
| `reset_metrics` | Resets the state of metrics accumulators |

Sources: [tasks/object_detection.py:56-324]()

## Task Data Flow

The following diagram illustrates how a typical task processes data through the Pix2Seq system:

```mermaid
flowchart LR
    subgraph "Data Input"
        Input["Raw Dataset"] --> Preprocess["preprocess_single()"]
        Preprocess --> |"Augmented\nExamples"| BatchPreprocess["preprocess_batched()"]
    end
    
    subgraph "Sequence Conversion"
        BatchPreprocess --> |"Training"| TrainSeq["Input/Target Sequences\nToken Weights"]
        BatchPreprocess --> |"Inference"| InferSeq["Image + Response\nSequence + Examples"]
    end
    
    subgraph "Model"
        TrainSeq --> ModelTrain["Model Training"]
        InferSeq --> ModelInfer["Model Inference"]
        ModelInfer --> |"pred_seq, logits"| Decode["Decode Sequence\nto Task-Specific Format"]
    end
    
    subgraph "Evaluation"
        Decode --> PostProcess["Post-Processing"]
        PostProcess --> Metrics["Compute Metrics"]
        PostProcess --> Visualize["Visualizations"]
    end
```

Sources: [tasks/object_detection.py:56-128]()

## Supported Tasks

### Object Detection

The object detection task represents bounding boxes and class labels as sequences. Each object is serialized as a sequence of tokens representing coordinates and class.

```mermaid
flowchart TD
    subgraph "Object Detection Sequence Representation"
        Image["Image"] --> Encoder["Encoder"]
        Encoder --> PromptObject["Prompt Sequence\n(Task ID)"]
        PromptObject --> Decoder["Autoregressive Decoder"]
        Decoder --> ObjectSeq["Object Sequence\n[y1, x1, y2, x2, class]"]
        ObjectSeq --> |"Repeat for each object"| NextObject["Next Object"]
    end
    
    subgraph "Implementation"
        PreprocessObj["Object Preprocessing\n- Filter images with no annotations\n- Image augmentation"]
        SequenceObj["Sequence Creation\n- Quantize coordinates\n- Serialize objects\n- Create prompt sequences"]
        InferObj["Inference\n- Generate sequence\n- Decode to bounding boxes"]
        EvalObj["Evaluation\n- COCO metrics\n- Visualization"]
    end
```

Sources: [tasks/object_detection.py:352-416]()

Object detection processes an image and produces a sequence where each object is represented by its bounding box coordinates (y1, x1, y2, x2) and class label. The coordinates are quantized into discrete bins and shifted to avoid conflicts with special tokens.

Key components:
- `build_response_seq_from_bbox`: Converts bounding boxes to sequences
- `decode_object_seq_to_bbox`: Decodes sequences back to bounding boxes
- COCO metrics for evaluation

Sources: [tasks/object_detection.py:102-118]()

### Instance Segmentation

Instance segmentation extends object detection by adding polygon points to represent object masks. The sequence format includes bounding box coordinates, class label, and points defining the object's mask.

```mermaid
flowchart TD
    subgraph "Instance Segmentation Sequence"
        ImageSeg["Image"] --> EncoderSeg["Encoder"]
        EncoderSeg --> PromptSeg["Prompt Sequence\n(Task ID)"]
        PromptSeg --> DecoderSeg["Autoregressive Decoder"]
        DecoderSeg --> SegSeq["Object Sequence\n[y1, x1, y2, x2, class, (mask points...)]"]
        SegSeq --> |"Repeat for each instance"| NextSeg["Next Instance"]
    end
    
    subgraph "Implementation Details"
        BoxSeg["Bounding Box Detection\n(Similar to Object Detection)"]
        MaskPoints["Mask Points Sampling\n- Select points along mask contour\n- Quantize coordinates"]
        MaskDecoding["Mask Reconstruction\n- Convert points back to masks\n- Post-process for smoothness"]
    end
```

Sources: [README.md:135-146]()

### Keypoint Detection

Keypoint detection locates specific points on objects (like joints on a person). The sequence includes bounding box, class, and coordinates for each keypoint.

```mermaid
flowchart TD
    subgraph "Keypoint Detection Sequence"
        ImageKey["Image"] --> EncoderKey["Encoder"]
        EncoderKey --> PromptKey["Prompt Sequence\n(Task ID)"]
        PromptKey --> DecoderKey["Autoregressive Decoder"]
        DecoderKey --> KeySeq["Object Sequence\n[y1, x1, y2, x2, class, (keypoint coordinates...)]"]
        KeySeq --> |"Repeat for each instance"| NextKey["Next Instance"]
    end
    
    subgraph "Implementation Details"
        BoxKey["Bounding Box Detection\n(Similar to Object Detection)"]
        KeypointCoords["Keypoint Coordinates\n- Quantize keypoint locations\n- Handle visibility flags"]
        KeypointEval["Evaluation\n- OKS metrics\n- Visualization"]
    end
```

Sources: [README.md:148-155]()

### Captioning

Image captioning generates a text description of an image. The sequence consists of text tokens describing the image content.

```mermaid
flowchart TD
    subgraph "Image Captioning Sequence"
        ImageCap["Image"] --> EncoderCap["Encoder"]
        EncoderCap --> PromptCap["Prompt Sequence\n(Task ID)"]
        PromptCap --> DecoderCap["Autoregressive Decoder"]
        DecoderCap --> CaptionSeq["Caption Sequence\n[text tokens...]"]
    end
    
    subgraph "Implementation Details"
        TextTokenization["Text Tokenization\n- Convert captions to token sequences"]
        TextGeneration["Text Generation\n- Sample caption tokens autoregressively"]
        CaptionEval["Evaluation\n- BLEU, CIDEr, ROUGE metrics"]
    end
```

Sources: [README.md:157-165]()

## Task Integration with the Model

Tasks are integrated with the Pix2Seq model through a standardized interface that converts task-specific data into sequences that the model can process.

```mermaid
flowchart LR
    subgraph "Task-Model Integration"
        TaskConfig["Task Configuration"] --> TaskInstance["Task Instance"]
        
        subgraph "Training Flow"
            Dataset["Dataset"] --> PreprocessSingle["Task.preprocess_single()"]
            PreprocessSingle --> PreprocessBatched["Task.preprocess_batched()"]
            PreprocessBatched --> |"images, input_seq,\ntarget_seq, token_weights"| ModelTrain["Model.call()"]
            ModelTrain --> |"logits"| ComputeLoss["Trainer.compute_loss()"]
        end
        
        subgraph "Inference Flow"
            InferImages["Input Images"] --> TaskInfer["Task.preprocess_batched()"]
            TaskInfer --> |"images, prompt_seq"| ModelInfer["Model.infer()"]
            ModelInfer --> |"pred_seq, logits"| TaskPostprocess["Task.postprocess_tpu()"]
            TaskPostprocess --> TaskEvaluate["Task.evaluate()"]
        end
    end
```

Sources: [tasks/object_detection.py:130-144]()

## Multi-Task Learning

Pix2Seq supports multi-task learning, where a single model is trained on multiple vision tasks simultaneously. Each task has its own task ID used as a prompt to signal to the model which task to perform.

```mermaid
flowchart TD
    subgraph "Multi-Task Processing"
        TaskPrompts["Task-Specific Prompts"] --> |"Object Detection"| ObjDetPrompt["Object Detection Prompt\n(Task ID 1)"]
        TaskPrompts --> |"Instance Segmentation"| InstSegPrompt["Instance Segmentation Prompt\n(Task ID 2)"]
        TaskPrompts --> |"Keypoint Detection"| KeypointPrompt["Keypoint Detection Prompt\n(Task ID 3)"]
        TaskPrompts --> |"Captioning"| CaptionPrompt["Captioning Prompt\n(Task ID 4)"]
        
        Image["Input Image"] --> SharedEncoder["Shared Encoder"]
        SharedEncoder --> SharedFeatures["Image Features"]
        
        SharedFeatures --> |"+ Object Detection Prompt"| ObjDetOutput["Object Detection Output"]
        SharedFeatures --> |"+ Instance Segmentation Prompt"| InstSegOutput["Instance Segmentation Output"]
        SharedFeatures --> |"+ Keypoint Detection Prompt"| KeypointOutput["Keypoint Detection Output"]
        SharedFeatures --> |"+ Captioning Prompt"| CaptionOutput["Captioning Output"]
    end
```

Sources: [README.md:53-59]()

## Task Configuration

Tasks are configured through a configuration system that specifies task-specific parameters such as quantization bins, maximum instances per image, and evaluation settings.

Example configuration parameters for tasks include:

| Parameter | Description |
|-----------|-------------|
| `quantization_bins` | Number of bins for coordinate quantization |
| `max_instances_per_image` | Maximum number of objects to detect in an image |
| `max_seq_len` | Maximum sequence length for the task |
| `noise_bbox_weight` | Weight for noisy bounding boxes in training |
| `temperature` | Temperature for sampling during inference |
| `top_k`, `top_p` | Parameters for controlling the sampling distribution |

Sources: [tasks/object_detection.py:43-52]()

## Conclusion

The Tasks system in Pix2Seq provides a flexible framework for implementing various computer vision tasks as sequence generation problems. By standardizing the interface between tasks and the model, Pix2Seq enables multi-task learning and a consistent approach to tackling different vision problems.

Each task implementation handles the conversion between task-specific data formats (bounding boxes, masks, keypoints, text) and sequences that can be processed by the encoder-decoder architecture. This unified sequence interface is the key innovation of Pix2Seq that allows it to address multiple vision tasks with a single architectural framework.

---

# Page: Object Detection

# Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [colabs/pix2seq_finetuning_object_detection.ipynb](colabs/pix2seq_finetuning_object_detection.ipynb)
- [colabs/pix2seq_inference_multitask.ipynb](colabs/pix2seq_inference_multitask.ipynb)
- [colabs/pix2seq_inference_object_detection.ipynb](colabs/pix2seq_inference_object_detection.ipynb)
- [configs/dataset_configs.py](configs/dataset_configs.py)
- [tasks/object_detection.py](tasks/object_detection.py)

</details>



## Purpose and Scope

This document details the implementation of object detection in the Pix2Seq framework. Pix2Seq approaches object detection as a sequence generation problem, where bounding boxes and class labels are predicted as sequences of tokens by an autoregressive decoder. This document covers the core implementation, data representation, training, inference, and evaluation components of the object detection task in Pix2Seq.

For related tasks like instance segmentation and keypoint detection, see the respective documentation sections.

## Conceptual Overview

Pix2Seq reformulates object detection as a language modeling task. Rather than using specialized prediction heads as in traditional object detection architectures, Pix2Seq generates sequences of coordinates and class labels via an autoregressive decoder. 

For object detection, the output sequence follows a specific format:
- Each object is represented by 5 tokens: `[y1, x1, y2, x2, class_id]`
- Coordinates are normalized and quantized values
- Class IDs are integers shifted by a vocabulary offset

This sequence-based approach allows object detection to be handled within the same framework as other vision tasks, enabling multi-task learning with a unified architecture.

```mermaid
flowchart TB
    subgraph "Object Detection as Sequence Generation"
        direction TB
        image["Input Image"] --> encoder["Image Encoder"]
        encoder --> features["Image Features"]
        features --> decoder["Autoregressive Decoder"]
        prompt["Task Prompt Token (10)"] --> decoder
        decoder --> sequence["Output Sequence:\ny1,x1,y2,x2,class_id,\ny1,x1,y2,x2,class_id,..."]
        sequence --> postprocess["Post-processing"]
        postprocess --> boxes["Bounding Boxes &\nClass Predictions"]
    end
```

Sources: [tasks/object_detection.py:35-47](). [colabs/pix2seq_inference_object_detection.ipynb:32-51]().

## Core Implementation

The object detection task is implemented in the `TaskObjectDetection` class, which is registered with the task registry under the name 'object_detection'. This class inherits from the base `task_lib.Task` class and handles all object detection-specific processing.

```mermaid
classDiagram
    class Task {
        +__init__(config)
        +preprocess_single(dataset, batch_duplicates, training)
        +preprocess_batched(batched_examples, training)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(batched_examples, pred_seq, logits)
        +postprocess_cpu(outputs, train_step)
        +evaluate(summary_writer, step, eval_tag)
    }
    
    class TaskObjectDetection {
        +__init__(config)
        +preprocess_single(dataset, batch_duplicates, training)
        +preprocess_batched(batched_examples, training)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(batched_examples, pred_seq, logits)
        +postprocess_cpu(outputs, train_step)
        +evaluate(summary_writer, step, eval_tag)
        +compute_scalar_metrics(step)
        +reset_metrics()
    }
    
    Task <|-- TaskObjectDetection
```

Sources: [tasks/object_detection.py:35-124]()

### Key Components

#### Task Configuration

The task relies on several key configuration parameters:

```
config.task.max_seq_len              # Maximum sequence length for outputs
config.task.quantization_bins        # Number of bins for coordinate quantization
config.task.max_instances_per_image  # Maximum number of objects per image
config.task.noise_bbox_weight        # Weight for noise bounding boxes
config.model.coord_vocab_shift       # Shift for coordinate vocabulary
```

Sources: [tasks/object_detection.py:42-47]()

#### Data Processing

The processing pipeline consists of two main stages:

1. **Single example preprocessing** (`preprocess_single`): Performs image augmentation and filtering.
2. **Batched preprocessing** (`preprocess_batched`): Quantizes and serializes object instances, creating input/target sequences and token weights.

The sequences are built by:
1. Quantizing bounding box coordinates
2. Shifting coordinates and class labels by vocabulary offsets
3. Flattening into a sequence format

Sources: [tasks/object_detection.py:56-128](), [tasks/object_detection.py:352-416]()

## Data Representation

### Sequence Format

Object detection data is represented as sequences with the following format:

1. **Prompt token**: A special token (ID 10) that indicates the object detection task
2. **Object sequences**: Each object is represented by 5 tokens: `[y1, x1, y2, x2, class_id]`
3. **End token**: A special token to indicate the end of the sequence

### Coordinate Quantization

Coordinates are normalized to the range [0, 1] and then quantized into discrete bins, enabling the model to output coordinates as discrete tokens:

```mermaid
flowchart LR
    subgraph "Coordinate Quantization Process"
        norm["Normalized Coordinates\n(0.0-1.0)"] --> quant["Quantization\n(0-bins-1)"] 
        quant --> shift["Vocabulary Shifting\n(+coord_vocab_shift)"]
        shift --> tokens["Coordinate Tokens"]
    end
```

Sources: [tasks/object_detection.py:375-379]()

### Class Label Encoding

Class labels undergo a similar process:

```mermaid
flowchart LR
    subgraph "Class Label Encoding"
        label["Class Label\n(1-N)"] --> shift["Vocabulary Shifting\n(+BASE_VOCAB_SHIFT)"] 
        shift --> token["Class Token"]
    end
```

During training, various label corruption strategies (like `rand_cls` and `real_n_fake_cls`) are used to improve robustness.

Sources: [tasks/object_detection.py:380-406]()

## Inference Process

The inference pipeline involves the following steps:

1. **Prepare Inputs**: Convert the input image to the expected format and create a prompt sequence consisting of the object detection task token.

2. **Model Inference**: The model takes the image and prompt sequence as input and generates a predicted sequence.

3. **Sequence Decoding**: The output sequence is decoded into bounding boxes and class labels.

4. **Post-processing**: Bounding boxes are rescaled to the original image size, and additional processing like score thresholding may be applied.

```python
# Inference flow (simplified from object_detection.py)
prompt_seq = task_utils.build_prompt_seq_from_task_id(self.task_vocab_id, prompt_shape=(bsz, 1))
pred_seq, logits, _ = model.infer(
    image, prompt_seq, encoded=None,
    max_seq_len=(config.max_instances_per_image_test * 5 + 1),
    temperature=config.temperature, top_k=config.top_k, top_p=config.top_p)
```

Sources: [tasks/object_detection.py:130-144]()

### Sequence Decoding

The `decode_object_seq_to_bbox` function converts the model's output sequences back into bounding boxes, class labels, and confidence scores:

```mermaid
flowchart LR
    subgraph "Sequence Decoding Process"
        seq["Output Sequence"] --> parse["Parse into\nGroups of 5"]
        parse --> split["Split into\nCoordinates and Classes"]
        split --> undo["Undo Vocabulary\nShifts"]
        undo --> dequant["Dequantize\nCoordinates"]
        dequant --> scaled["Scaled Coordinates\n& Class Predictions"]
    end
```

Sources: [tasks/object_detection.py:146-175]()

## Evaluation

Object detection models are evaluated using standard COCO metrics:

1. **Precision and Recall**: Calculated at various IoU thresholds
2. **Average Precision (AP)**: Calculated for each class and averaged
3. **AP@IoU=0.5, AP@IoU=0.75**: AP at specific IoU thresholds
4. **AP_small, AP_medium, AP_large**: AP for different object sizes

The `evaluate` method in `TaskObjectDetection` handles the evaluation process, using the COCO evaluation tools.

Sources: [tasks/object_detection.py:270-312]()

## Visualization

The repository includes visualization tools for object detection results:

```python
# Visualization function (simplified)
def add_image_summary_with_bbox(images, bboxes, classes, scores, category_names, image_ids, step, tag, max_images_shown=3):
  new_images = []
  for image_, boxes_, scores_, classes_ in zip(images, bboxes, scores, classes):
    keep_indices = np.where(classes_ > 0)[0]
    image = vis_utils.visualize_boxes_and_labels_on_image_array(
        image=image_,
        boxes=boxes_[keep_indices],
        classes=classes_[keep_indices],
        scores=scores_[keep_indices],
        category_index=category_names,
        use_normalized_coordinates=True,
        min_score_thresh=0.1,
        max_boxes_to_draw=100)
    new_images.append(tf.image.convert_image_dtype(image, tf.float32))
  return new_images
```

Sources: [tasks/object_detection.py:327-349]()

## Usage Examples

### Inference with Pretrained Models

Pix2Seq provides several pretrained object detection models with different backbones and resolutions:

| Backbone | Image size | COCO AP | Example location |
|----------|------------|---------|------------------|
| ResNet-50 | 640x640 | 39.1 | gs://pix2seq/coco_det_finetune/resnet_640x640 |
| ResNet-50 (C4) | 640x640 | 44.7 | gs://pix2seq/coco_det_finetune/resnetc_640x640 |
| ViT-B | 640x640 | 44.2 | gs://pix2seq/coco_det_finetune/vit_b_640x640 |
| ViT-L | 640x640 | 47.6 | gs://pix2seq/coco_det_finetune/vit_l_640x640 |

To perform inference with a pretrained model:

1. Load the model and configuration
2. Create a prompt sequence for object detection
3. Run inference
4. Decode and visualize the results

Sources: [colabs/pix2seq_inference_object_detection.ipynb:30-90]()

### Fine-tuning on Custom Datasets

To fine-tune a Pix2Seq model for object detection on a custom dataset:

1. Create a custom dataset class that implements the necessary features and labels
2. Configure the model and training parameters
3. Set up the training loop
4. Fine-tune the model
5. Evaluate the results

Sources: [colabs/pix2seq_finetuning_object_detection.ipynb:30-192]()

## Implementation Details

### Task Registry and Configuration

The object detection task is registered in the task registry and configured through a configuration dictionary:

```python
@task_lib.TaskRegistry.register('object_detection')
class TaskObjectDetection(task_lib.Task):
  """Object detection task with coco metric evaluation."""

  def __init__(self, config: ml_collections.ConfigDict):
    super().__init__(config)

    if config.task.get('max_seq_len', 'auto') == 'auto':
      self.config.task.max_seq_len = config.task.max_instances_per_image * 5
    self._category_names = task_utils.get_category_names(
        config.dataset.get('category_names_path'))
    metric_config = config.task.get('metric')
    if metric_config and metric_config.get('name'):
      self._coco_metrics = metric_registry.MetricRegistry.lookup(
          metric_config.name)(config)
    else:
      self._coco_metrics = None
```

Sources: [tasks/object_detection.py:35-52]()

### Key Methods

The `TaskObjectDetection` class implements several key methods:

- **preprocess_single**: Filters and augments individual examples from the dataset
- **preprocess_batched**: Creates input and target sequences from batched examples
- **infer**: Performs inference given the model and preprocessed outputs
- **postprocess_tpu**: Organizes results after fitting the batched examples
- **postprocess_cpu**: Post-processes outputs, computes metrics, and creates visualizations
- **evaluate**: Evaluates results on accumulated outputs

Sources: [tasks/object_detection.py:56-324]()

## Conclusion

Pix2Seq's approach to object detection as a sequence generation problem offers a unified framework for various vision tasks. The implementation in `TaskObjectDetection` handles all aspects of the process, from data preparation to model inference and evaluation. This sequence-based approach allows object detection to share the same architecture and training process as other tasks like instance segmentation, keypoint detection, and image captioning.

---

# Page: Instance Segmentation and Keypoint Detection

# Instance Segmentation and Keypoint Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tasks/instance_segmentation.py](tasks/instance_segmentation.py)
- [tasks/keypoint_detection.py](tasks/keypoint_detection.py)

</details>



## Purpose and Scope

This document describes the implementation of instance segmentation and keypoint detection tasks in the Pix2Seq framework. While object detection (covered in [Object Detection](#3.2.1)) predicts bounding boxes and classes, instance segmentation adds pixel-precise masks for each object, and keypoint detection adds anatomical keypoints (like joints for human poses). Both tasks leverage Pix2Seq's sequence-based approach, representing visual concepts as sequences that can be generated via autoregressive decoders.

## Overview

In Pix2Seq, instance segmentation and keypoint detection follow the same core concept: transforming visual recognition problems into sequence prediction tasks. Both tasks extend basic object detection by:

1. First obtaining object bounding boxes (either predicted or from ground truth)
2. Then using these boxes as context to predict more detailed annotations (polygon points or keypoints)
3. Converting these sequence predictions back into spatial representations (masks or keypoint coordinates)

```mermaid
flowchart LR
    subgraph Input["Input Processing"]
        image["Input Image"]
    end
    
    subgraph Detection["Object Detection"]
        image --> boxes["Bounding Boxes"]
        image --> classes["Object Classes"]
    end
    
    subgraph Detail["Instance Details"]
        boxes --> insPrompt["Instance-specific Prompts"]
        classes --> insPrompt
        insPrompt --> seqGen["Sequence Generation"]
    end
    
    subgraph Output["Task-Specific Output"]
        seqGen --> polygons["Polygon Points\n(Instance Segmentation)"]
        seqGen --> keypoints["Keypoints\n(Keypoint Detection)"]
        polygons --> masks["Binary Masks"]
    end
```

Sources: [tasks/instance_segmentation.py:130-172](), [tasks/keypoint_detection.py:139-198]()

## Implementation Architecture

Both instance segmentation and keypoint detection are implemented as subclasses of the base `Task` class, with similar processing pipelines but task-specific details:

```mermaid
classDiagram
    class Task {
        +preprocess_single()
        +preprocess_batched()
        +infer()
        +postprocess_tpu()
        +postprocess_cpu()
        +evaluate()
    }
    
    class TaskInstanceSegmentation {
        +task_vocab_id
        +_coco_metrics
        +preprocess_single()
        +preprocess_batched()
        +infer()
        +postprocess_tpu()
        +postprocess_cpu()
        +evaluate()
    }
    
    class TaskKeypointDetection {
        +task_vocab_id
        +_coco_metrics
        +preprocess_single()
        +preprocess_batched()
        +infer()
        +postprocess_tpu()
        +postprocess_cpu()
        +evaluate()
    }
    
    Task <|-- TaskInstanceSegmentation
    Task <|-- TaskKeypointDetection
```

Sources: [tasks/instance_segmentation.py:36-38](), [tasks/keypoint_detection.py:35-37]()

### Data Flow Pipeline

Both tasks follow this general processing pipeline:

```mermaid
flowchart TD
    subgraph Preprocessing["Preprocessing"]
        dataset["Dataset"] --> preprocess["preprocess_single()"]
        preprocess --> batched["preprocess_batched()"]
        batched --> model["Model Input"]
    end
    
    subgraph Inference["Inference"]
        model --> detectionPrompt["Task ID + Prompt\n(Object Detection)"]
        detectionPrompt --> detectionOutput["Bounding Boxes\nand Classes"]
        detectionOutput --> instancePrompt["Instance-specific Prompts"]
        instancePrompt --> instanceOutput["Predicted Sequences"]
    end
    
    subgraph Postprocessing["Postprocessing"]
        instanceOutput --> decode["Decode Sequences to Points"]
        decode --> rescale["Rescale to Original Image"]
        rescale --> taskOutput["Task-specific Output\n(Masks or Keypoints)"]
    end
    
    subgraph Evaluation["Evaluation"]
        taskOutput --> metrics["COCO Metrics"]
        taskOutput --> viz["Visualization"]
    end
```

Sources: [tasks/instance_segmentation.py:54-128, 174-242](), [tasks/keypoint_detection.py:54-128, 202-282]()

## Instance Segmentation Details

Instance segmentation in Pix2Seq represents object masks as sequences of polygon vertex coordinates. The system handles the conversion between these sequence representations and binary masks.

### Key Components

1. **Sequence Representation**: Object masks are represented as sequences of (x,y) coordinates defining polygon vertices
2. **Polygon to Mask Conversion**: Predicted polygon points are converted to binary masks for evaluation
3. **Ensemble Mechanism**: Multiple predicted masks can be aggregated for better quality

### Sequence Format

For instance segmentation, the sequence follows this structure:

```
[TASK_ID] [CLASS] [YMIN] [XMIN] [YMAX] [XMAX] [Y1] [X1] [Y2] [X2] ... [Yn] [Xn]
```

Where:
- `[TASK_ID]`: Token identifying instance segmentation task
- `[CLASS]`, `[YMIN]`, `[XMIN]`, `[YMAX]`, `[XMAX]`: Object class and bounding box
- `[Y1]`, `[X1]`, ...: Coordinates of polygon vertices defining the mask

Sources: [tasks/instance_segmentation.py:97-113]()

### Inference Process

During inference, the process follows these steps:

1. If not using ground truth boxes, first predict object bounding boxes
2. For each detected object, create an instance-specific prompt with task ID, box, and class
3. Generate sequences of polygon points for each instance
4. Convert polygon points to masks using the COCO mask utility
5. Optionally ensemble multiple mask predictions for better quality

```mermaid
flowchart TD
    subgraph Inference["Inference Pipeline"]
        direction LR
        image["Image"] --> boxPred["Box Prediction"]
        boxPred --> prompt["Build Instance Prompts"]
        prompt --> seqGen["Generate Point Sequences"]
        seqGen --> convert["Convert to RLE Masks"]
        convert --> ensemble["Ensemble Multiple Predictions"]
    end
    
    subgraph Components["Key Functions"]
        buildPrompt["build_instance_prompt_seq()"]
        decodePts["decode_instance_seq_to_points()"]
        toMask["segment_to_mask_rle()"]
        ensembleFn["ensemble_mask_np()"]
    end
    
    prompt --- buildPrompt
    seqGen --- decodePts
    convert --- toMask
    ensemble --- ensembleFn
```

Sources: [tasks/instance_segmentation.py:130-172](), [tasks/instance_segmentation.py:407-449]()

### Mask Conversion and Ensemble

The system uses these key functions for mask processing:

- `segment_to_mask_rle()`: Converts polygon segments to RLE-encoded masks
- `mask_rle_to_mask_np()`: Converts RLE masks to NumPy arrays
- `ensemble_mask_np()`: Combines multiple mask predictions via averaging

Sources: [tasks/instance_segmentation.py:407-449]()

## Keypoint Detection Details

Keypoint detection predicts anatomical keypoints (e.g., joints for human poses) for each detected object. It handles visibility states and provides mechanisms for handling missing keypoints.

### Key Components

1. **Keypoint Representation**: Sequences of (x,y) coordinates for predefined keypoints
2. **Visibility Handling**: Special tokens to indicate invisible keypoints
3. **Missing Keypoint Strategies**: Approaches for handling missing keypoints (e.g., using bounding box center)

### Sequence Format

For keypoint detection, the sequence follows this structure:

```
[TASK_ID] [CLASS] [YMIN] [XMIN] [YMAX] [XMAX] [Y1] [X1] [Y2] [X2] ... [Yn] [Xn]
```

Where:
- `[TASK_ID]`: Token identifying keypoint detection task
- `[CLASS]`, `[YMIN]`, `[XMIN]`, `[YMAX]`, `[XMAX]`: Object class and bounding box
- `[Y1]`, `[X1]`, ...: Coordinates of keypoints (with special values for invisible keypoints)

Sources: [tasks/keypoint_detection.py:93-107]()

### Invisible Keypoint Handling

Keypoint detection has a mechanism for handling invisible or missing keypoints:

1. During training, keypoints can be randomly masked as invisible for robustness
2. During inference, invisible keypoints can be:
   - Suppressed in the output
   - Replaced with the bounding box center
3. For evaluation, different strategies for handling invisible keypoints are available

```mermaid
flowchart TD
    subgraph Training["Training"]
        trainPoints["Keypoint Sequence"] --> randomMask["Random Masking"]
        randomMask --> specToken["Special Invisible Tokens"]
    end
    
    subgraph Inference["Inference"]
        keypoints["Predicted Keypoints"] --> detectInv["Detect Invisible Tokens"]
        detectInv --> strategies["Handling Strategies"]
        strategies --> boxCenter["Replace with\nBox Center"]
        strategies --> suppress["Suppress\nInvisible Token"]
    end
```

Sources: [tasks/keypoint_detection.py:108-132](), [tasks/keypoint_detection.py:255-267]()

### Handling of Missing Keypoints

The system implements several strategies for handling missing or invisible keypoints:

```python
# Strategy 1: Replace invisible keypoint with bbox center
pred_points = tf.where(tf.cast(invisible_point, tf.bool),
                       bbox_center_points, pred_points)

# Strategy 2: Replace instance with no visible keypoint with bbox center (commented out)
# no_keypoint = tf.reduce_prod(utils.tf_float32(invisible_point), -1)
# pred_points = tf.where(tf.cast(tf.expand_dims(no_keypoint, -1), tf.bool),
#                        bbox_center_points, pred_points)
```

Sources: [tasks/keypoint_detection.py:260-267]()

## Evaluation and Metrics

Both tasks use COCO evaluation metrics for performance assessment:

### COCO Metrics Integration

```mermaid
flowchart TD
    subgraph Preprocessing["Metric Setup"]
        config["Metric Config"] --> metricReg["Metric Registry Lookup"]
        metricReg --> cocoMetric["COCO Metrics Instance"]
    end
    
    subgraph Evaluation["Evaluation Flow"]
        prediction["Task Predictions"] --> recordPred["Record Predictions"]
        recordPred --> computeMetrics["Compute Metrics"]
        computeMetrics --> log["Log Metrics"]
    end
    
    subgraph Results["Results Storage"]
        recordPred --> storage["Store Predictions"]
        storage --> resultFile["Result Pickle File"]
    end
```

Sources: [tasks/instance_segmentation.py:326-353](), [tasks/keypoint_detection.py:343-369]()

## Visualization

Both tasks implement specialized visualization functions to display predictions:

- **Instance Segmentation**: `add_image_summary_with_mask()` - Visualizes predicted masks with colored overlays
- **Keypoint Detection**: `add_image_summary_with_keypoints()` - Visualizes keypoints with connections between joints

The keypoint visualization includes a predefined skeleton that connects keypoints representing human joints:

```python
keypoint_edges = [
    [16, 14], [14, 12], [17, 15], [15, 13], [12, 13], [6, 12],
    [7, 13], [6, 7], [6, 8], [7, 9], [8, 10], [9, 11], [2, 3],
    [1, 2], [1, 3], [2, 4], [3, 5], [4, 6], [5, 7]
]
```

Sources: [tasks/instance_segmentation.py:365-383](), [tasks/keypoint_detection.py:382-411]()

## Usage with Multi-Task Models

Both instance segmentation and keypoint detection can be used with the multi-task Pix2Seq models as shown in the README examples:

### Instance Segmentation Evaluation

```bash
config=configs/config_multi_task.py:instance_segmentation@coco/2017_instance_segmentation,vit-b
val_file_pattern=gs://pix2seq/multi_task/data/coco/det_boxes/vit_b_640x640/*.tfrecord
num_samples=8  # Number of masks to aggregate
model_dir=/tmp/pix2seq_eval_ins
python3 run.py --config=$config --model_dir=$model_dir --mode=eval \
  --config.dataset.val_file_pattern=$val_file_pattern \
  --config.task.ensemble_num_samples=$num_samples
```

### Keypoint Detection Evaluation

```bash
config="configs/config_multi_task.py:keypoint_detection@coco/2017_keypoint_detection,vit-b"
val_file_pattern=gs://pix2seq/multi_task/data/coco/det_boxes/vit_b_640x640/*.tfrecord
model_dir=/tmp/pix2seq_eval_key
python3 run.py --config=$config --model_dir=$model_dir --mode=eval \
  --config.dataset.val_file_pattern=$val_file_pattern
```

Sources: [README.md:135-154]()

## Summary

Instance segmentation and keypoint detection in Pix2Seq demonstrate how complex vision tasks can be unified under a sequence-based approach. Both tasks:

1. Extend object detection by adding more detailed annotations
2. Convert spatial coordinates into sequences during preprocessing
3. Generate predictions as sequences that are decoded back to spatial coordinates
4. Use task-specific postprocessing to handle the unique aspects of each task
5. Share evaluation methodology through COCO metrics

This unified approach allows these diverse tasks to be handled by a single model architecture with task-specific prompts and decoders.

---

# Page: Dataset System

# Dataset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/coco.py](data/coco.py)
- [data/data_utils.py](data/data_utils.py)
- [data/dataset.py](data/dataset.py)

</details>



This document describes the dataset system in Pix2Seq, which handles loading, processing, and transforming data for various vision tasks. The dataset system is designed to provide a consistent interface while supporting different data sources and formats, and offering extensive data preprocessing capabilities.

For information about tasks that use these datasets, see [Tasks](#3.2). For information about the training and evaluation pipeline that consumes these datasets, see [Training and Evaluation](#3.4).

## Overview

The Pix2Seq Dataset System provides a unified interface for handling various data sources while supporting task-specific requirements. It consists of a base `Dataset` class, specializations for different data formats, a registry for dynamic dataset selection, and utility functions for data preprocessing.

```mermaid
flowchart TB
    subgraph DatasetSystem["Pix2Seq Dataset System"]
        DatasetBase["Dataset Abstract Base Class"]
        DatasetRegistry["Dataset Registry"]
        TFDSDataset["TFDSDataset"]
        TFRecordDataset["TFRecordDataset"]
        DataUtils["Data Utilities"]
        
        TFDSDataset -->|"extends"| DatasetBase
        TFRecordDataset -->|"extends"| DatasetBase
        DatasetBase -->|"registers with"| DatasetRegistry
        DatasetBase -->|"uses"| DataUtils
    end
    
    subgraph DatasetImplementations["Dataset Implementations"]
        COCO1["COCO Object Detection"]
        COCO2["COCO Instance Segmentation"]
        COCO3["COCO Keypoint Detection"]
        COCO4["COCO Captioning"]
        
        COCO1 & COCO2 & COCO3 & COCO4 -->|"extend"| TFRecordDataset
    end
    
    subgraph Consumers["Consumers"]
        Tasks["Tasks"]
        Training["Training Loop"]
        Evaluation["Evaluation Loop"]
    end
    
    DatasetSystem -->|"provides data to"| Consumers
```

Sources: [data/dataset.py:1-292](), [data/data_utils.py:1-997](), [data/coco.py:1-306]()

## Dataset Class Hierarchy

The dataset system is built around a core abstract base class and specializations for different data formats.

```mermaid
classDiagram
    class Dataset {
        <<abstract>>
        +__init__(config)
        +extract(example, training)*
        +load_dataset(input_context, training)*
        +parse_example(example, training)
        +filter_example(example, training)
        +pipeline(process_single_example, global_batch_size, training)
        +num_train_examples*
        +num_eval_examples*
    }
    
    class TFDSDataset {
        +__init__(config)
        +load_dataset(input_context, training)
        +num_train_examples
        +num_eval_examples
    }
    
    class TFRecordDataset {
        +__init__(config)
        +load_dataset(input_context, training)
        +get_feature_map(training)*
        +parse_example(example, training)
        +num_train_examples
        +num_eval_examples
    }
    
    class CocoObjectDetectionTFRecordDataset {
        +get_feature_map(training)
        +filter_example(example, training)
        +extract(example, training)
    }
    
    class CocoInstanceSegmentationTFRecordDataset {
        +get_feature_map(training)
        +filter_example(example, training)
        +extract(example, training)
    }
    
    class CocoKeypointDetectionTFRecordDataset {
        +get_feature_map(training)
        +filter_example(example, training)
        +set_invisible_points(keypoints)
        +extract(example, training)
    }
    
    class CocoCaptioningTFRecordDataset {
        +get_feature_map(training)
        +filter_example(example, training)
        +extract(example, training)
    }
    
    Dataset <|-- TFDSDataset
    Dataset <|-- TFRecordDataset
    TFRecordDataset <|-- CocoObjectDetectionTFRecordDataset
    TFRecordDataset <|-- CocoInstanceSegmentationTFRecordDataset
    TFRecordDataset <|-- CocoKeypointDetectionTFRecordDataset
    TFRecordDataset <|-- CocoCaptioningTFRecordDataset
```

Sources: [data/dataset.py:54-173](), [data/dataset.py:175-220](), [data/dataset.py:222-289](), [data/coco.py:48-306]()

### Base Dataset Class

The `Dataset` abstract base class defines the core interface for all dataset implementations:

- **extract**: Extracts features and annotations into a flat dictionary
- **load_dataset**: Loads the dataset from the source
- **parse_example**: Parses examples from the dataset format
- **filter_example**: Filters examples based on criteria
- **pipeline**: Creates a data processing pipeline

Sources: [data/dataset.py:54-173]()

### Specialized Dataset Classes

Two primary specializations handle different data sources:

1. **TFDSDataset**: For loading from TensorFlow Datasets
   - Handles sharding across devices
   - Manages splits for training and evaluation

2. **TFRecordDataset**: For loading from TFRecord files
   - Requires implementing `get_feature_map` for parsing examples
   - Handles both tf.train.Example and tf.train.SequenceExample formats

Sources: [data/dataset.py:175-220](), [data/dataset.py:222-289]()

## Dataset Registry and Selection

Datasets are registered with a registry pattern, allowing dynamic selection at runtime:

```mermaid
flowchart LR
    Config["Task Configuration"] -->|"dataset.name"| RegisteredDatasets
    
    subgraph RegisteredDatasets["Dataset Registry"]
        direction TB
        COCO_OD["COCO Object Detection"]
        COCO_IS["COCO Instance Segmentation"]
        COCO_KP["COCO Keypoint Detection"]
        COCO_CAP["COCO Captioning"]
    end
    
    RegisteredDatasets -->|"selected dataset"| DS["Dataset Instance"]
    DS -->|"creates"| Pipeline["Data Pipeline"]
    Pipeline -->|"provides"| BatchedData["Batched Examples"]
```

Sources: [data/dataset.py:29](), [data/coco.py:48](), [data/coco.py:99](), [data/coco.py:171](), [data/coco.py:267]()

Dataset registration is performed with the `@DatasetRegistry.register('name')` decorator, which adds the dataset class to the registry. For example:

```python
@dataset_lib.DatasetRegistry.register('coco/2017_object_detection')
class CocoObjectDetectionTFRecordDataset(dataset_lib.TFRecordDataset):
    # Implementation...
```

Sources: [data/coco.py:48-97]()

## Dataset Pipeline Workflow

The dataset pipeline orchestrates data loading, preprocessing, and transformation:

```mermaid
flowchart TB
    Load["load_dataset()"] --> Cache["cache (optional)"]
    Cache --> Shuffle["shuffle (training only)"]
    Shuffle --> Parse["parse_example()"]
    Parse --> Filter["filter_example()"]
    Filter --> Extract["extract()"]
    Extract --> ProcessSingle["process_single_example()"]
    ProcessSingle --> Batch["batch"]
    Batch --> FlattenDims["flatten_dims (optional)"]
    FlattenDims --> Prefetch["prefetch"]
    
    subgraph "Task-Specific Processing"
        ProcessSingle
    end
```

Sources: [data/dataset.py:88-152]()

The pipeline method handles:

1. **Loading data**: From TFDS or TFRecord sources
2. **Optional caching**: When configured
3. **Shuffling**: For training data
4. **Parsing**: Converting from serialized formats
5. **Filtering**: Removing invalid examples
6. **Extraction**: Converting to a consistent format
7. **Task-specific processing**: For individual examples
8. **Batching**: Creating batches of examples
9. **Dimension flattening**: For duplicated batches
10. **Prefetching**: For performance optimization

Sources: [data/dataset.py:88-152]()

## Data Preprocessing

The dataset system includes extensive utilities for data preprocessing:

### Image Transformations

- **Resizing**: Scale images while preserving aspect ratio
- **Cropping**: Random crop, fixed size crop, center crop
- **Flipping**: Horizontal flipping for data augmentation
- **Color jittering**: Brightness, contrast, saturation adjustments

### Coordinate Transformations

- **Normalized coordinates**: All coordinates are normalized to [0, 1]
- **Coordinate mapping**: Handle transformations for boxes, polygons, keypoints
- **Flipping coordinates**: Special handling for symmetric keypoints

Sources: [data/data_utils.py:29-104](), [data/data_utils.py:212-252](), [data/data_utils.py:440-472](), [data/data_utils.py:490-531]()

### Example Training Preprocessing Pipeline

```mermaid
flowchart LR
    Image["Input Image"] --> ConvertType["Convert to float32"]
    ConvertType --> ScaleJitter["Scale Jitter"]
    ScaleJitter --> Crop["Fixed Size Crop"]
    Crop --> Flip["Random Horizontal Flip"]
    Flip --> ColorJitter["Color Jitter"]
    ColorJitter --> Filter["Filter Invalid Objects"]
    Filter --> Reorder["Reorder Object Instances"]
    Reorder --> InjectNoise["Inject Noise Instances"]
    InjectNoise --> Pad["Pad Image to Max Size"]
    Pad --> Truncate["Truncate/Pad to Max Instances"]
```

Sources: [data/data_utils.py:715-752]()

### Example Evaluation Preprocessing Pipeline

```mermaid
flowchart LR
    Image["Input Image"] --> Resize["Resize Image"]
    Resize --> Pad["Pad Image to Max Size"]
    Pad --> Truncate["Truncate/Pad to Max Instances"]
```

Sources: [data/data_utils.py:755-768]()

## Example Implementations

The codebase includes several implementations for COCO dataset tasks:

### COCO Object Detection

- Loads images and bounding box annotations
- Handles object categories and instance labels
- Filters examples with no instances during training

Sources: [data/coco.py:48-97]()

### COCO Instance Segmentation

- Extends detection with polygon segmentation masks
- Manages maximum points per object
- Handles crowd instances

Sources: [data/coco.py:99-169]()

### COCO Keypoint Detection

- Supports human pose keypoint detection
- Handles visibility of keypoints
- Filters based on minimum score thresholds

Sources: [data/coco.py:171-264]()

### COCO Captioning

- Manages image captions
- Limits captions per image based on configuration

Sources: [data/coco.py:267-306]()

## Data Utilities

The dataset system includes utility functions for advanced preprocessing:

### Object Instance Augmentation

- **Jittering bounding boxes**: Add noise to box coordinates
- **Generating noise instances**: Create synthetic negative examples
- **Shifting bounding boxes**: Move boxes without changing dimensions
- **Random bounding boxes**: Generate completely random boxes

Sources: [data/data_utils.py:267-400]()

### Instance Manipulation

- **Instance reordering**: Random, area-based, or distance-based ordering
- **Instance truncation/padding**: Handle variable numbers of instances
- **Instance filtering**: Remove invalid or crowded instances

Sources: [data/data_utils.py:412-437](), [data/data_utils.py:474-486](), [data/data_utils.py:693-713]()

### Point and Coordinate Utilities

- **Flatten/unflatten points**: Convert between flat and structured representations
- **Handle out-of-frame points**: Special handling for points outside the image

Sources: [data/data_utils.py:126-142](), [data/data_utils.py:144-160](), [data/data_utils.py:570-578]()

## Configuration

Dataset configuration is provided through the config system, with key parameters including:

| Parameter | Description |
|-----------|-------------|
| `dataset.name` | Dataset identifier for registry lookup |
| `dataset.tfds_name` or `dataset.train_file_pattern` | Source data location |
| `dataset.train_split`/`dataset.eval_split` | Data splits for train/eval |
| `dataset.cache_dataset` | Whether to cache dataset in memory |
| `dataset.buffer_size` | Shuffle buffer size |
| `dataset.batch_duplicates` | Number of times to duplicate each batch |
| `task.max_instances_per_image` | Maximum object instances per image |
| `task.max_points_per_object` | Maximum points per object (for polygons/keypoints) |
| `task.unbatch` | Whether to unbatch instances |
| `task.crop_to_bbox` | Whether to crop images to object bounding boxes |

Sources: [data/dataset.py:57-60](), [data/dataset.py:104-146]()

## Dataset Mixing

The system supports mixing multiple datasets with specified weights:

```python
mix_datasets(input_fns, weights)
```

This allows training on multiple data sources simultaneously, with sampling according to the specified probability weights.

Sources: [data/dataset.py:32-51]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/model.py](models/model.py)
- [run.py](run.py)

</details>



This document describes the training and evaluation system of Pix2Seq, explaining how models are trained on different tasks and how their performance is evaluated. The system is designed to support distributed training across multiple devices (TPUs or GPUs) and handles various tasks like object detection, instance segmentation, keypoint detection, and image captioning.

## System Overview

The Pix2Seq training and evaluation system is orchestrated by the main `run.py` script, which sets up the training environment, distributes computation across devices, manages checkpoints, and collects metrics. The system is highly configurable through a comprehensive configuration system (for details, see [Configuration System](#4)).

```mermaid
flowchart TD
    subgraph "Training and Evaluation System"
        Run["run.py main entry point"] --> |"mode=train"| Training["perform_training()"]
        Run --> |"mode=eval"| Evaluation["perform_evaluation()"]
        
        Training --> BuildTrainData["build_tasks_and_datasets()"]
        Training --> TrainerSetup["Initialize Trainer"]
        Training --> TrainLoop["Training Loop"]
        
        Evaluation --> BuildEvalData["build_tasks_and_datasets()"]
        Evaluation --> ModelSetup["Initialize Model"]
        Evaluation --> EvalLoop["Evaluation Loop"]
        
        TrainLoop --> Checkpoint["Checkpoint Management"]
        TrainLoop --> Metrics["Metrics Computation"]
        
        EvalLoop --> EvalMetrics["Evaluation Metrics"]
        EvalLoop --> ResultsExport["Export Results to JSON"]
    end
```

Sources: [run.py:17-316](), [README.md:94-95]()

## Training Pipeline

The training pipeline in Pix2Seq follows a well-defined workflow from configuration to model training. The system handles multiple tasks and datasets, distributed training across devices, and checkpointing.

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        Config["Configuration Loading"] --> Strategy["Distribution Strategy Setup"]
        Strategy --> TasksDatasets["Tasks & Datasets Creation"]
        TasksDatasets --> TrainerInit["Trainer Initialization"]
        TrainerInit --> TrainLoop["Training Loop"]
        
        subgraph "Training Loop Details"
            PreprocessBatch["Preprocess Examples"] --> ComputeLoss["Compute Task Losses"]
            ComputeLoss --> GradientCalculation["Calculate Gradients"]
            GradientCalculation --> ApplyGradients["Apply Gradients"]
            ApplyGradients --> UpdateMetrics["Update Metrics"]
            UpdateMetrics --> CheckpointSave["Save Checkpoint"]
        end
    end
```

Sources: [run.py:213-263](), [models/model.py:86-128]()

### Key Components of Training

The training process involves several key components that work together:

1. **Distribution Strategy**: Handles parallel computation across multiple devices (TPUs or GPUs)
2. **Trainer**: Manages model updates, loss computation, and optimization
3. **Tasks**: Handle task-specific preprocessing and metrics
4. **Datasets**: Provide data for training and evaluation

#### Training Workflow

1. The system begins by loading the configuration and setting up the distribution strategy
2. Tasks and datasets are created according to the configuration
3. A trainer is initialized with the model, optimizer, and learning rate schedule
4. The training loop processes batches of data and updates the model
5. Checkpoints are saved at regular intervals
6. Metrics are computed and logged to TensorBoard

```mermaid
classDiagram
    class RunSystem {
        +build_tasks_and_datasets(config, training)
        +perform_training(config, datasets, tasks, train_steps, steps_per_loop, num_train_examples, strategy)
        +perform_evaluation(config, dataset, task, eval_steps, ckpt, strategy)
    }
    
    class Trainer {
        +__init__(config, model_dir, num_train_examples, train_steps)
        +train_step(examples, tasks, strategy)
        +compute_loss(preprocessed_outputs)
        +check_checkpoint_restored()
        +reset()
    }
    
    class Task {
        +preprocess_single(dataset, batch_duplicates, training)
        +preprocess_batched(batched_examples, training)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(batched_examples, pred_seq, logits)
        +postprocess_cpu(outputs)
        +evaluate(summary_writer, train_step, tag)
    }
    
    class Dataset {
        +pipeline(process_single_example, global_batch_size, training)
    }
    
    RunSystem --> Trainer : creates
    RunSystem --> Task : creates
    RunSystem --> Dataset : creates
    Trainer --> Task : uses for preprocessing
```

Sources: [run.py:213-263](), [models/model.py:30-175]()

### Training Step Implementation

The core of the training process is the `train_step` method, which:

1. Preprocesses batched examples using task-specific preprocessing
2. Computes losses for each task
3. Calculates gradients
4. Applies gradients to update model parameters
5. Updates metrics

The implementation supports multi-task learning by computing losses for each task and weighting them according to task-specific weights.

Sources: [models/model.py:86-128]()

## Evaluation Pipeline

The evaluation pipeline is responsible for assessing model performance on validation or test data. It restores model checkpoints, runs inference, and computes task-specific metrics.

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        CheckpointIterator["Checkpoint Iterator"] --> RestoreModel["Restore Model"]
        RestoreModel --> BuildDataset["Build Evaluation Dataset"]
        BuildDataset --> SingleStepSetup["Setup Evaluation Step"]
        SingleStepSetup --> EvalLoop["Evaluation Loop"]
        EvalLoop --> Postprocess["Postprocess Results"]
        Postprocess --> ComputeMetrics["Compute Metrics"]
        ComputeMetrics --> WriteResults["Write Results"]
    end
```

Sources: [run.py:138-210]()

### Evaluation Process

The evaluation process involves:

1. Restoring the model from a checkpoint
2. Creating an evaluation dataset
3. Running inference on batches of data
4. Postprocessing the model outputs
5. Computing evaluation metrics
6. Writing results to JSON files and TensorBoard

For object detection and instance segmentation tasks, the system uses COCO metrics (AP, AP50, AP75, etc.) to evaluate performance. For captioning tasks, it may use metrics like BLEU, METEOR, or CIDEr.

The system continuously monitors the checkpoint directory and evaluates new checkpoints as they become available.

```mermaid
classDiagram
    class EvaluationFlow {
        +restore_checkpoint(ckpt)
        +create_eval_dataset(config)
        +run_single_step(iterator)
        +postprocess_results(outputs)
        +compute_metrics(results)
        +write_results(metrics, step)
    }
    
    class ModelInference {
        +preprocess_batched(examples, training=False)
        +infer(model, preprocessed_outputs)
        +postprocess_tpu(outputs)
        +postprocess_cpu(outputs)
    }
    
    class EvaluationMetrics {
        +evaluate(summary_writer, train_step, tag)
        +compute_coco_metrics(results)
        +write_json_results(results, path)
    }
    
    EvaluationFlow --> ModelInference : uses
    EvaluationFlow --> EvaluationMetrics : uses
```

Sources: [run.py:138-210](), [README.md:110-114]()

## Distribution Strategies

Pix2Seq supports distributed training and evaluation across multiple devices using TensorFlow's distribution strategies. The system automatically configures the appropriate strategy based on the available hardware.

### Supported Strategies

1. **TPUStrategy**: For training on TPUs
2. **MirroredStrategy**: For training on multiple GPUs
3. **OneDeviceStrategy**: For training on a single device

The distribution strategy is built by the `utils.build_strategy` function and is used to distribute computations across devices.

```mermaid
flowchart LR
    subgraph "Distribution Strategies"
        StrategySetup["utils.build_strategy()"] --> CheckTPU{"use_tpu?"}
        CheckTPU -->|"Yes"| TPUStrategy["TPUStrategy"]
        CheckTPU -->|"No"| CheckGPUs{"Multiple GPUs?"}
        CheckGPUs -->|"Yes"| MirroredStrategy["MirroredStrategy"]
        CheckGPUs -->|"No"| OneDeviceStrategy["OneDeviceStrategy"]
    end
```

Sources: [run.py:268](), [README.md:91]()

## Checkpoint Management

The system manages model checkpoints to save and restore training progress. Checkpoints include the model weights, optimizer state, and global step.

### Checkpoint Operations

1. **Saving Checkpoints**: Checkpoints are saved at regular intervals during training
2. **Restoring Checkpoints**: For evaluation or resuming training
3. **Checkpoint Management**: Keeping a fixed number of recent checkpoints

For pretrained models, the system can initialize from a checkpoint specified in the configuration.

```mermaid
flowchart TD
    subgraph "Checkpoint Management"
        InitCheckpoint["Initialize Checkpoint"] --> SaveCheckpoint["Save Checkpoint"]
        SaveCheckpoint --> RestoreCheckpoint["Restore Checkpoint"]
        
        InitCheckpoint -->|"pretrained_ckpt in config"| LoadPretrained["Load Pretrained Weights"]
        InitCheckpoint -->|"model_dir has checkpoint"| ResumeTraining["Resume Training"]
        
        RestoreCheckpoint -->|"For Evaluation"| EvalCheckpoint["Evaluate Checkpoint"]
        RestoreCheckpoint -->|"For Training"| ContinueTraining["Continue Training"]
    end
```

Sources: [models/model.py:62-72](), [run.py:147-149]()

## Training Configuration

The Pix2Seq system uses a comprehensive configuration system to control training and evaluation parameters. Here are the key configuration options related to training and evaluation:

| Configuration Section | Key Parameters | Description |
|----------------------|----------------|-------------|
| `train` | `batch_size` | Global batch size for training |
| `train` | `epochs` | Number of training epochs |
| `train` | `steps` | Number of training steps (alternative to epochs) |
| `train` | `checkpoint_epochs` | Save checkpoint every N epochs |
| `train` | `checkpoint_steps` | Save checkpoint every N steps |
| `train` | `keep_checkpoint_max` | Maximum number of checkpoints to keep |
| `eval` | `batch_size` | Batch size for evaluation |
| `eval` | `steps` | Number of evaluation steps (if specified) |
| `eval` | `checkpoint_dir` | Directory to load checkpoints from |
| `eval` | `tag` | Tag to identify evaluation run |
| `optimization` | `optimizer` | Optimizer type (adam, adamw, sgd) |
| `optimization` | `learning_rate` | Base learning rate |
| `optimization` | `learning_rate_schedule` | LR schedule (linear, cosine) |
| `optimization` | `warmup_epochs` | Number of warmup epochs |
| `optimization` | `weight_decay` | Weight decay factor |

Sources: [run.py:284-292](), [models/model.py:44-56](), [README.md:99-101]()

## Example Training and Evaluation Commands

Below are examples of commands to train and evaluate models in Pix2Seq:

### Training Command

```bash
python3 run.py --mode=train \
  --model_dir=/tmp/model_dir \
  --config=configs/config_det_finetune.py \
  --config.train.batch_size=32 \
  --config.train.epochs=20 \
  --config.optimization.learning_rate=3e-5
```

### Evaluation Command

```bash
python3 run.py --mode=eval \
  --model_dir=/tmp/model_dir \
  --config=configs/config_det_finetune.py \
  --config.dataset.coco_annotations_dir=/path/to/annotations \
  --config.eval.batch_size=40
```

Sources: [README.md:94-101](), [README.md:110-114]()

## Monitoring and Debugging

Pix2Seq provides several options for monitoring training progress and debugging issues:

1. **TensorBoard Integration**: Training and evaluation metrics are logged to TensorBoard
2. **Progress Logging**: The system logs training progress, including completed steps, ETA, and steps per second
3. **Eager Execution**: Setting `--run_eagerly=True` enables interactive debugging
4. **Checkpoint Verification**: The system verifies that checkpoints are correctly restored

```mermaid
flowchart LR
    subgraph "Monitoring and Debugging"
        TrainingProgress["Training Progress"] --> TensorBoard["TensorBoard"]
        TrainingProgress --> ConsoleLogging["Console Logging"]
        
        Debugging["Debugging Options"] --> EagerExecution["--run_eagerly=True"]
        Debugging --> CheckpointVerification["Checkpoint Verification"]
    end
```

Sources: [run.py:266-267](), [README.md:101-102](), [models/model.py:134-140]()

## Multi-Task Training and Evaluation

Pix2Seq supports training and evaluating models on multiple tasks. The system can handle different tasks and datasets in a single training run, computing task-specific losses and metrics.

### Multi-Task Training

For multi-task training, the system:

1. Creates task and dataset instances for each task
2. Computes losses for each task
3. Weights the losses according to task-specific weights
4. Updates the model using the combined gradient

### Multi-Task Evaluation

For multi-task evaluation, the system evaluates each task separately. For tasks like instance segmentation and keypoint detection that depend on object detection results, the system can use pre-computed detection boxes.

```mermaid
flowchart TD
    subgraph "Multi-Task System"
        TaskRegistry["Task Registry"] --> ObjectDetection["Object Detection Task"]
        TaskRegistry --> InstanceSegmentation["Instance Segmentation Task"]
        TaskRegistry --> KeypointDetection["Keypoint Detection Task"]
        TaskRegistry --> Captioning["Captioning Task"]
        
        Training["Multi-Task Training"] --> CombineLosses["Combine Task Losses"]
        CombineLosses --> UpdateModel["Update Model"]
        
        Evaluation["Multi-Task Evaluation"] --> EvalObjectDetection["Evaluate Object Detection"]
        EvalObjectDetection --> SaveBoxes["Save Detection Boxes"]
        SaveBoxes --> EvalInstanceSegmentation["Evaluate Instance Segmentation"]
        SaveBoxes --> EvalKeypointDetection["Evaluate Keypoint Detection"]
        Evaluation --> EvalCaptioning["Evaluate Captioning"]
    end
```

Sources: [run.py:76-135](), [README.md:119-166]()

## Summary

The Pix2Seq training and evaluation system provides a comprehensive framework for training vision models using a sequence generation approach. It supports distributed training across TPUs and GPUs, multi-task learning, checkpointing, and extensive evaluation capabilities. The system is highly configurable and extensible, allowing for different model architectures, tasks, and datasets.

By following the pattern described in this document, users can train and evaluate Pix2Seq models for various computer vision tasks, including object detection, instance segmentation, keypoint detection, and image captioning.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config_det_finetune.py](configs/config_det_finetune.py)
- [configs/config_multi_task.py](configs/config_multi_task.py)
- [requirements.txt](requirements.txt)

</details>



The Pix2Seq configuration system provides a flexible and modular way to define model architectures, training parameters, and task-specific settings. This page documents the structure and components of the configuration system, explaining how to use existing configurations and create customized ones for different tasks.

## Configuration System Overview

The configuration system in Pix2Seq uses a hierarchical dictionary-like structure to organize settings for models, tasks, datasets, optimization, training, and evaluation. Configurations are defined in Python files and returned by the `get_config()` function.

```mermaid
graph TD
    subgraph "Configuration File Structure"
        Config["Config"] --> ModelConfig["model: dict"]
        Config --> TasksConfig["tasks: list[dict]"]
        Config --> DatasetsConfig["datasets: list[dict]"]
        Config --> OptimizationConfig["optimization: dict"]
        Config --> TrainConfig["train: dict"]
        Config --> EvalConfig["eval: dict"]
        Config --> TokenizerConfig["tokenizer: dict (optional)"]
    end
```

Sources: [configs/config_det_finetune.py:77-142](), [configs/config_multi_task.py:184-248]()

## Configuration Components

### Model Configuration

Model configuration defines the architecture, dimensions, and other key parameters of the model:

```mermaid
graph TD
    subgraph "Model Configuration"
        ModelConfig["model: dict"] --> ModelName["name (encoder_ar_decoder)"]
        ModelConfig --> ImageSize["image_size (height, width)"]
        ModelConfig --> MaxSeqLen["max_seq_len"]
        ModelConfig --> VocabSize["vocab_size"]
        ModelConfig --> CoordVocabShift["coord_vocab_shift"]
        ModelConfig --> TextVocabShift["text_vocab_shift"]
        ModelConfig --> SharedDecEmb["shared_decoder_embedding"]
        ModelConfig --> PatchSize["patch_size"]
        ModelConfig --> PosEncoding["pos_encoding"]
        ModelConfig --> PretrainedCkpt["pretrained_ckpt"]
        ModelConfig --> ArchitectureParams["architecture-specific params"]
    end
```

Sources: [configs/config_det_finetune.py:84-102](), [configs/config_multi_task.py:191-208]()

### Task Configuration

Task configurations define task-specific parameters such as maximum instances per image, quantization bins, transforms, and evaluation metrics:

```mermaid
graph TD
    subgraph "Task Configuration"
        TaskConfig["task: dict"] --> Name["name (e.g., object_detection)"]
        TaskConfig --> VocabID["vocab_id"]
        TaskConfig --> ImageSize["image_size"]
        TaskConfig --> QuantBins["quantization_bins"]
        TaskConfig --> MaxInst["max_instances_per_image"]
        TaskConfig --> TaskTransforms["train_transforms/eval_transforms"]
        TaskConfig --> TaskSpecificParams["task-specific parameters"]
        TaskConfig --> Metric["metric (name, parameters)"]
    end
```

Sources: [configs/config_det_finetune.py:43-67](), [configs/config_multi_task.py:43-175]()

### Configuration Structure Code Example

Here's a simplified example of the configuration structure:

```
config = D(
    dataset=dataset_list[0],     # Primary dataset
    datasets=dataset_list,       # All datasets for multi-task
    
    task=task_d_list[0],         # Primary task
    tasks=task_d_list,           # All tasks
    
    model=D(
        name='encoder_ar_decoder',
        image_size=(640, 640),
        max_seq_len=512,
        vocab_size=3000,
        coord_vocab_shift=1000,
        text_vocab_shift=3000,
        # ... more model parameters
    ),
    
    optimization=D( /* ... */ ),
    train=D( /* ... */ ),
    eval=D( /* ... */ ),
)
```

Sources: [configs/config_det_finetune.py:77-135](), [configs/config_multi_task.py:184-248]()

## Configuration Types

Pix2Seq provides different configuration templates for various use cases:

### Object Detection Configuration

The object detection configuration (`config_det_finetune.py`) provides settings for fine-tuning and evaluating object detection models on datasets like COCO.

Key features:
- Object bounding box quantization
- Noise object handling
- Class label corruption options
- Decoding parameters (temperature, top_k, top_p)

Sources: [configs/config_det_finetune.py:1-171]()

### Multi-Task Configuration

The multi-task configuration (`config_multi_task.py`) allows combining multiple tasks such as object detection, instance segmentation, keypoint detection, and captioning in a single model.

Key features:
- Support for multiple tasks with their specific parameters
- Shared encoder architecture among tasks
- Task-specific vocabularies and transforms
- Support for text tokenization via SentencePiece

Sources: [configs/config_multi_task.py:1-285]()

## Configuration Structure Relationship

The following diagram illustrates how different parts of the configuration relate to each other and to the code modules they configure:

```mermaid
flowchart TD
    subgraph "Configuration System"
        ConfigFile["Configuration Files\n(config_*.py)"] --> get_config["get_config() function"]
        get_config --> ConfigDict["Configuration Dictionary"]
    end
    
    subgraph "Runtime Components"
        ModelComponents["Model Components"]
        TaskComponents["Task Components"]
        DatasetComponents["Dataset Components"]
        TrainingComponents["Training Loop"]
        EvalComponents["Evaluation Loop"]
    end
    
    ConfigDict -- "model section" --> ModelComponents
    ConfigDict -- "tasks section" --> TaskComponents
    ConfigDict -- "datasets section" --> DatasetComponents
    ConfigDict -- "optimization & train sections" --> TrainingComponents
    ConfigDict -- "eval section" --> EvalComponents
```

Sources: [configs/config_det_finetune.py:28-142](), [configs/config_multi_task.py:27-255]()

## Configuration Parameters

### Common Model Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `name` | Model architecture name | `'encoder_ar_decoder'` |
| `image_size` | Input image dimensions | `(640, 640)` |
| `max_seq_len` | Maximum sequence length | `512` |
| `vocab_size` | Total vocabulary size | `3000` or `35000` |
| `coord_vocab_shift` | Shift for coordinate tokens | `1000` |
| `text_vocab_shift` | Shift for text tokens | `3000` |
| `patch_size` | Size of image patches | `16` |
| `pos_encoding` | Positional encoding type | `'sin_cos'` |
| `pretrained_ckpt` | Path to pretrained checkpoint | Varies by architecture |

Sources: [configs/config_det_finetune.py:84-102](), [configs/config_multi_task.py:191-208]()

### Common Task Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `name` | Task name | `'object_detection'` |
| `vocab_id` | Task-specific vocabulary ID | `10` |
| `quantization_bins` | Number of quantization bins | `1000` |
| `max_instances_per_image` | Maximum objects per image | `100` |
| `train_transforms` | Data transforms for training | Function reference |
| `eval_transforms` | Data transforms for evaluation | Function reference |
| `weight` | Task weight for multi-task learning | `1.0` |
| `metric` | Evaluation metric configuration | `D(name='coco_object_detection')` |

Sources: [configs/config_det_finetune.py:43-67](), [configs/config_multi_task.py:43-175]()

## Architecture Selection

The configuration system supports different encoder architectures through the `architecture_config_map` dictionary. These are applied to the base configuration:

```mermaid
flowchart TD
    subgraph "Architecture Selection"
        ConfigString["Configuration String\n(task,architecture)"] --> TaskVar["Task Variant"]
        ConfigString --> ArchVar["Encoder Variant\n(resnet, vit-b, etc.)"]
        
        ArchVar --> arch_config_map["architecture_config_map[variant]"]
        
        arch_config_map --> BaseConfig["Base Model Configuration"]
        
        BaseConfig --> FinalConfig["Final Model Configuration"]
    end
```

Sources: [configs/config_det_finetune.py:138-140](), [configs/config_multi_task.py:251-253]()

## Task-Specific Configurations

The configuration system has specialized sections for different computer vision tasks:

```mermaid
graph TD
    subgraph "Task-Specific Configurations"
        TaskConfigs["task_config_map"] --> ObjDet["object_detection"]
        TaskConfigs --> InstSeg["instance_segmentation"]
        TaskConfigs --> KeyPoint["keypoint_detection"]
        TaskConfigs --> Caption["captioning"]
        TaskConfigs --> PanopticSeg["panoptic_segmentation"]
    end
    
    ObjDet --> ObjDetParams["- quantization_bins\n- max_instances_per_image\n- eos_token_weight\n- noise_bbox_weight"]
    InstSeg --> InstSegParams["- max_points_per_object\n- ensemble parameters\n- crop_to_bbox"]
    KeyPoint --> KeyPointParams["- max_points_per_object\n- invisible_token_weight\n- crop_to_bbox_pad_scale"]
    Caption --> CaptionParams["- captions_per_image\n- input_seq_drop_rate"]
    PanopticSeg --> PanSegParams["- object_order\n- min_pixels"]
```

Sources: [configs/config_multi_task.py:43-175]()

## Creating and Customizing Configurations

To create a new configuration or customize an existing one:

1. Start with an existing configuration file as a template
2. Modify the `get_config()` function to accept your desired configuration parameters
3. Update the configuration dictionaries for your specific needs
4. Ensure all required parameters for your tasks and models are properly defined

When creating a custom configuration, pay attention to:
- Vocabulary sizes and shifts (must be large enough for all tasks)
- Image sizes (consistent across model and tasks)
- Task-specific parameters (transforms, max instances, etc.)
- Relationships between tasks (for multi-task configurations)

Sources: [configs/config_det_finetune.py:28-142](), [configs/config_multi_task.py:27-255]()

## Checkpoint Configuration

The configuration system supports specifying pretrained checkpoints and evaluation checkpoints:

```mermaid
flowchart LR
    subgraph "Checkpoint Configuration"
        PretrainedFunctions["get_obj365_pretrained_checkpoint()"] --> PretrainedPath["Pretrained Checkpoint Path"]
        PretrainedPath --> ModelConfig["model.pretrained_ckpt"]
        
        EvalCheckpointFunctions["get_coco_finetuned_checkpoint()"] --> EvalPath["Evaluation Checkpoint Path"]
        EvalPath --> EvalConfig["eval.checkpoint_dir"]
    end
```

Sources: [configs/config_det_finetune.py:147-170](), [configs/config_multi_task.py:258-284]()

## Using the Configuration System

To use a configuration:

1. Import the configuration module
2. Call the `get_config()` function with optional configuration string
3. Pass the configuration to the model, trainer, or evaluation code

Example:
```python
from configs import config_det_finetune

# Get default configuration
config = config_det_finetune.get_config()

# Or get a specific configuration variant
config = config_det_finetune.get_config('object_detection@coco/2017_object_detection,vit-b')
```

The configuration string format is typically `task@dataset,architecture`, where multiple tasks can be combined with `+`.

Sources: [configs/config_det_finetune.py:28-32](), [configs/config_multi_task.py:27-36]()

This documentation covers the main aspects of the Pix2Seq configuration system. For information about specific model architectures, see [Model Architecture](#3.1).

---

# Page: Object Detection and Multi-Task Configs

# Object Detection and Multi-Task Configs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config_det_finetune.py](configs/config_det_finetune.py)
- [configs/config_multi_task.py](configs/config_multi_task.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document details the configuration system for object detection and multi-task learning in the Pix2Seq framework. It covers the structure, parameters, and customization options for both object detection-specific configurations and multi-task configurations that support various computer vision tasks simultaneously.

The document focuses on the configuration files `config_det_finetune.py` and `config_multi_task.py`, explaining how they define model architecture, task parameters, optimization settings, training parameters, and evaluation parameters for different vision tasks.

## Configuration System Overview

The Pix2Seq configuration system uses a dictionary-like structure (`D` class) to organize hierarchical parameters for models, tasks, datasets, optimization, training, and evaluation. Configurations can be customized by specifying task variants and encoder architecture variants.

### Configuration Structure Diagram

```mermaid
flowchart TD
    subgraph "Configuration Structure"
        Config["Config Object"]
        Model["model: dict"]
        Task["task: dict"]
        Tasks["tasks: list"]
        Dataset["dataset: dict"]
        Datasets["datasets: list"]
        Optim["optimization: dict"]
        Train["train: dict"]
        Eval["eval: dict"]
        Tokenizer["tokenizer: dict (multi-task only)"]
    end

    Config --> Model
    Config --> Task
    Config --> Tasks
    Config --> Dataset
    Config --> Datasets
    Config --> Optim
    Config --> Train
    Config --> Eval
    Config --> Tokenizer

    subgraph "Implementations"
        GetConfig["get_config()"]
        DetConfig["config_det_finetune.py"]
        MultiConfig["config_multi_task.py"]
    end

    GetConfig --> |"returns"| Config
    DetConfig --> |"implements"| GetConfig
    MultiConfig --> |"implements"| GetConfig
```

Sources: [configs/config_det_finetune.py:27-142](), [configs/config_multi_task.py:27-255]()

## Object Detection Configuration

The object detection configuration is defined in `config_det_finetune.py` and is designed for fine-tuning and evaluating object detection models.

### Key Components

```mermaid
classDiagram
    class DetectionConfig {
        get_config()
        get_obj365_pretrained_checkpoint()
        get_coco_finetuned_checkpoint()
    }
    
    class TaskConfig {
        name: "object_detection"
        vocab_id: 10
        image_size: (640, 640)
        quantization_bins: 1000
        max_instances_per_image: 100
        train_transforms
        eval_transforms
        noise_bbox_weight: 1.0
        eos_token_weight: 0.1
        class_label_corruption: "rand_n_fake_cls"
        metric: "coco_object_detection"
    }
    
    class ModelConfig {
        name: "encoder_ar_decoder"
        image_size: (640, 640)
        max_seq_len: 512
        vocab_size: 3000
        coord_vocab_shift: 1000
        text_vocab_shift: 3000
        architecture_params: from_encoder_variant
    }
    
    class OptimConfig {
        optimizer: "adamw"
        learning_rate: 3e-5
        weight_decay: 0.05
        warmup_epochs: 2
    }
    
    class TrainConfig {
        batch_size: 32
        epochs: 40
        checkpoint_epochs: 1
    }
    
    class EvalConfig {
        batch_size: 8
        checkpoint_dir: ""
    }
    
    DetectionConfig --> TaskConfig: creates
    DetectionConfig --> ModelConfig: creates
    DetectionConfig --> OptimConfig: creates
    DetectionConfig --> TrainConfig: creates
    DetectionConfig --> EvalConfig: creates
```

Sources: [configs/config_det_finetune.py:28-142]()

### Object Detection Task Configuration

The object detection task configuration specifies parameters for processing object detection data and training models.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | string | `'object_detection'` | Task name identifier |
| `vocab_id` | int | `10` | Vocabulary ID for the task |
| `image_size` | tuple | `(640, 640)` | Input image dimensions |
| `quantization_bins` | int | `1000` | Number of bins for coordinate quantization |
| `max_instances_per_image` | int | `100` | Maximum objects per image for training |
| `max_instances_per_image_test` | int | `100` | Maximum objects per image for testing |
| `noise_bbox_weight` | float | `1.0` | Weight for noisy bounding boxes during training |
| `eos_token_weight` | float | `0.1` | Weight for end-of-sequence token |
| `class_label_corruption` | string | `'rand_n_fake_cls'` | Class label corruption strategy |
| `top_k` | int | `0` | Top-k parameter for sampling |
| `top_p` | float | `0.4` | Nucleus sampling parameter |
| `temperature` | float | `1.0` | Temperature for sampling |
| `weight` | float | `1.0` | Task weight for multi-task learning |

Sources: [configs/config_det_finetune.py:43-67]()

### Model Configuration

The model configuration defines the encoder-decoder architecture used for object detection.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | string | `'encoder_ar_decoder'` | Model type |
| `image_size` | tuple | `(640, 640)` | Input image dimensions |
| `max_seq_len` | int | `512` | Maximum sequence length |
| `vocab_size` | int | `3000` | Vocabulary size |
| `coord_vocab_shift` | int | `1000` | Coordinate vocabulary shift |
| `text_vocab_shift` | int | `3000` | Text vocabulary shift |
| `use_cls_token` | bool | `False` | Whether to use classification token |
| `shared_decoder_embedding` | bool | `True` | Whether to share decoder embeddings |
| `decoder_output_bias` | bool | `True` | Whether to use bias in decoder output |
| `patch_size` | int | `16` | Image patch size |
| `drop_path` | float | `0.1` | Path dropout rate |
| `drop_units` | float | `0.1` | Unit dropout rate |
| `drop_att` | float | `0.0` | Attention dropout rate |
| `dec_proj_mode` | string | `'mlp'` | Decoder projection mode |
| `pos_encoding` | string | `'sin_cos'` | Position encoding type for encoder |
| `pos_encoding_dec` | string | `'learned'` | Position encoding type for decoder |
| `pretrained_ckpt` | string | varies | Path to pretrained checkpoint |

Sources: [configs/config_det_finetune.py:84-102]()

## Multi-Task Configuration

The multi-task configuration in `config_multi_task.py` extends the object detection configuration to support multiple vision tasks simultaneously, including object detection, instance segmentation, keypoint detection, captioning, and panoptic segmentation.

### Task Flow Diagram

```mermaid
flowchart LR
    subgraph "Multi-Task Configuration"
        direction TB
        Config["get_config()"]
        ParseArgs["Parse task_variant,\nencoder_variant"]
        SplitTasks["Split task_variant\ninto tasks+datasets"]
        CreateTaskConfigs["Create task configs\nfrom task_config_map"]
        CreateDatasetConfigs["Create dataset configs"]
        BuildConfig["Build final config object"]
        ReturnConfig["Return config"]
    end

    Config --> ParseArgs
    ParseArgs --> SplitTasks
    SplitTasks --> CreateTaskConfigs
    SplitTasks --> CreateDatasetConfigs
    CreateTaskConfigs --> BuildConfig
    CreateDatasetConfigs --> BuildConfig
    BuildConfig --> ReturnConfig
    
    subgraph "Task Configurations"
        ObjDet["object_detection\nconfig"]
        InstSeg["instance_segmentation\nconfig"]
        Keypoint["keypoint_detection\nconfig"]
        Caption["captioning\nconfig"]
        Panoptic["panoptic_segmentation\nconfig"]
    end
    
    CreateTaskConfigs --> ObjDet
    CreateTaskConfigs --> InstSeg
    CreateTaskConfigs --> Keypoint
    CreateTaskConfigs --> Caption
    CreateTaskConfigs --> Panoptic
```

Sources: [configs/config_multi_task.py:27-255]()

### Supported Tasks

The multi-task configuration supports the following tasks:

1. **Object Detection** - Identifying objects and their bounding boxes
2. **Instance Segmentation** - Segmenting individual object instances
3. **Keypoint Detection** - Locating keypoints on objects
4. **Image Captioning** - Generating textual descriptions of images
5. **Panoptic Segmentation** - Comprehensive scene segmentation

Each task has its own configuration parameters in the `task_config_map` within `config_multi_task.py`.

Sources: [configs/config_multi_task.py:43-175]()

### Task-Specific Configurations

#### Instance Segmentation Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | string | `'instance_segmentation'` | Task name |
| `vocab_id` | int | `11` | Vocabulary ID |
| `object_detection_vocab_id` | int | `10` | Vocabulary ID for object detection |
| `max_points_per_object` | int | `128` | Maximum points per object mask |
| `shuffle_polygon_start_point` | bool | `False` | Whether to shuffle polygon start points |
| `use_gt_box_at_test` | bool | `True` | Whether to use ground truth boxes at test time |
| `ensemble_num_samples` | int | `8` | Number of samples for ensemble |
| `ensemble_threshold` | float | `0.5` | Threshold for ensemble |
| `unbatch` | bool | `False` | Whether to unbatch examples |
| `crop_to_bbox` | bool | `False` | Whether to crop to bounding box |

#### Keypoint Detection Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | string | `'keypoint_detection'` | Task name |
| `vocab_id` | int | `12` | Vocabulary ID |
| `object_detection_vocab_id` | int | `10` | Vocabulary ID for object detection |
| `max_points_per_object` | int | `17` | Maximum keypoints per object |
| `invisible_token_weight` | float | `0.1` | Weight for invisible keypoint tokens |
| `unbatch` | bool | `True` | Whether to unbatch examples |
| `crop_to_bbox` | bool | `True` | Whether to crop to bounding box |
| `crop_to_bbox_pad_scale` | float | `0.5` | Padding scale for bbox cropping |

#### Captioning Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | string | `'captioning'` | Task name |
| `vocab_id` | int | `13` | Vocabulary ID |
| `max_seq_len` | int | `128` | Maximum sequence length |
| `captions_per_image` | int | `5` | Number of captions per image |
| `input_seq_drop_rate` | float | `0.5` | Input sequence dropout rate |
| `eos_token_weight` | float | `0.1` | End-of-sequence token weight |

Sources: [configs/config_multi_task.py:74-156]()

## Configuration Parameters

### Common Configuration Parameters

Both object detection and multi-task configurations share similar parameters for optimization, training, and evaluation.

#### Optimization Parameters

| Parameter | Type | Object Detection Default | Multi-Task Default | Description |
|-----------|------|--------------------------|-------------------|-------------|
| `optimizer` | string | `'adamw'` | `'adamw'` | Optimizer type |
| `learning_rate` | float | `3e-5` | `1e-4` | Learning rate |
| `end_lr_factor` | float | `0.01` | `0.01` | End learning rate factor |
| `warmup_epochs` | int | `2` | `10` | Warmup epochs |
| `weight_decay` | float | `0.05` | `0.05` | Weight decay |
| `beta1` | float | `0.9` | `0.9` | Beta1 parameter for Adam |
| `beta2` | float | `0.95` | `0.95` | Beta2 parameter for Adam |
| `learning_rate_schedule` | string | `'linear'` | `'linear'` | Learning rate schedule |

#### Training Parameters

| Parameter | Type | Object Detection Default | Multi-Task Default | Description |
|-----------|------|--------------------------|-------------------|-------------|
| `batch_size` | int | `32` | `128` | Batch size |
| `epochs` | int | `40` | `100` | Number of epochs |
| `checkpoint_epochs` | int | `1` | `1` | Checkpoint frequency in epochs |
| `keep_checkpoint_max` | int | `5` | `10` | Maximum number of checkpoints to keep |
| `loss_type` | string | `'xent'` | `'xent'` | Loss type |

#### Evaluation Parameters

| Parameter | Type | Object Detection Default | Multi-Task Default | Description |
|-----------|------|--------------------------|-------------------|-------------|
| `tag` | string | `'eval'` | `'eval'` | Evaluation tag |
| `checkpoint_dir` | string | `''` | `''` | Checkpoint directory |
| `batch_size` | int | `8` | `8` | Batch size for evaluation |
| `steps` | int | `0` | `0` | Number of evaluation steps (0 means full validation set) |

Sources: [configs/config_det_finetune.py:104-135](), [configs/config_multi_task.py:211-242]()

## Configuration Workflow

The following diagram illustrates how the configuration system works in the Pix2Seq framework:

```mermaid
sequenceDiagram
    participant U as User
    participant R as run.py
    participant C as get_config()
    participant M as Model
    participant T as Tasks
    participant D as Datasets

    U->>R: Run with task_variant,encoder_variant
    R->>C: Call get_config(config_str)
    C->>C: Parse config_str
    C->>C: Build task configs
    C->>C: Build dataset configs
    C->>C: Build model config
    C->>C: Build optimization config
    C->>C: Build train/eval configs
    C->>R: Return complete config
    R->>M: Initialize model with config.model
    R->>T: Initialize tasks with config.tasks
    R->>D: Initialize datasets with config.datasets
    R->>R: Start training/evaluation
```

Sources: [configs/config_det_finetune.py:27-142](), [configs/config_multi_task.py:27-255]()

## Custom Configuration

### Specifying Task and Architecture Variants

The configuration system allows users to specify task variants and encoder architecture variants. For example:

- Task variant: `'object_detection@coco/2017_object_detection'`
- Encoder variant: `'vit-b'`

These variants determine which tasks to include and which encoder architecture to use.

### Supported Encoder Architectures

The following encoder architectures are supported:

1. `'resnet'` - ResNet-based encoder
2. `'resnet-c'` - ResNet-C encoder
3. `'vit-b'` - Vision Transformer Base
4. `'vit-l'` - Vision Transformer Large

Each architecture has pre-trained checkpoints available for fine-tuning.

Sources: [configs/config_det_finetune.py:147-157](), [configs/config_multi_task.py:258-269]()

## Using Pretrained Checkpoints

Both configuration files provide functions to obtain pretrained checkpoints:

1. `get_obj365_pretrained_checkpoint(encoder_variant)` - Returns the path to a checkpoint pretrained on Objects365 dataset
2. `get_coco_finetuned_checkpoint(encoder_variant, image_size)` - Returns the path to a checkpoint fine-tuned on COCO dataset

These functions make it easy to load pretrained models for fine-tuning or evaluation.

Sources: [configs/config_det_finetune.py:147-170](), [configs/config_multi_task.py:258-278]()

## Configuration Use in the Workflow

The configuration object generated by `get_config()` is passed to various components of the Pix2Seq system:

1. Model initialization uses `config.model`
2. Task initialization uses `config.task` or `config.tasks`
3. Dataset creation uses `config.dataset` or `config.datasets`
4. Optimization setup uses `config.optimization`
5. Training loop uses `config.train`
6. Evaluation loop uses `config.eval`

The configuration system ensures that all components are properly initialized and configured to work together seamlessly.

Sources: [configs/config_det_finetune.py:77-136](), [configs/config_multi_task.py:184-248]()

---

# Page: Diffusion Model Configs

# Diffusion Model Configs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config_diffusion_base.py](configs/config_diffusion_base.py)
- [configs/config_diffusion_cifar10d.py](configs/config_diffusion_cifar10d.py)

</details>



This document details the configuration system for diffusion models in the Pix2Seq framework. It covers the structure, parameters, and customization options for diffusion model configurations. For information about object detection and multi-task configurations, see [Object Detection and Multi-Task Configs](#4.1). For details about diffusion model implementations, see [Diffusion Models](#5).

## Overview of Diffusion Model Configurations

Diffusion model configurations in Pix2Seq define all parameters required for training and evaluating diffusion-based image generation models. The configuration system follows a hierarchical structure with base configurations that can be extended or customized for specific datasets or model architectures.

```mermaid
flowchart TD
    subgraph "Diffusion Config Structure"
        BaseConfig["config_diffusion_base.py\nBase Configuration"]
        SpecificConfig["config_diffusion_cifar10d.py\nDataset-specific Configuration"]
        
        BaseConfig --> SpecificConfig

        BaseConfig --> ArchConfig["Architecture Configs\n(transunet, tape)"]
        BaseConfig --> DatasetConfig["Dataset Configs\n(cifar10, imagenet2012, etc.)"]
        BaseConfig --> ModelConfig["Model Parameters\n(schedule, sampler, etc.)"]
        BaseConfig --> OptConfig["Optimization Parameters"]
        BaseConfig --> TrainConfig["Training Parameters"]
        BaseConfig --> EvalConfig["Evaluation Parameters"]
    end
```

Sources: [configs/config_diffusion_base.py:24-236](), [configs/config_diffusion_cifar10d.py:26-37]()

## Base Configuration Structure

The base diffusion model configuration is defined in `config_diffusion_base.py` and consists of several component sections:

### Model Configuration

The core configuration for the diffusion model includes parameters that define the diffusion process, sampling strategy, and model behavior:

```mermaid
classDiagram
    class ModelConfig {
        name: str
        train_schedule: str
        infer_schedule: str
        pred_type: str
        loss_type: str
        infer_iterations: int
        sampler_name: str
        conditional: str
        self_cond: str
        b_type: str
        b_scale: float
        self_cond_rate: float
        guidance: float
        cond_dropout: float
    }
    
    ModelConfig -- DiffusionModels : "used by"
```

Sources: [configs/config_diffusion_base.py:162-192]()

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `name` | Model implementation to use | `'image_diffusion_model'`, `'image_discrete_diffusion_model'` |
| `train_schedule` | Noise schedule for training | `'cosine'` |
| `infer_schedule` | Noise schedule for inference | `'cosine'` |
| `pred_type` | Target for model prediction | `'eps'`, `'x'`, `'x_softmax_xent'` |
| `loss_type` | Loss function type | `'eps'` |
| `infer_iterations` | Number of sampling steps | `100`, `250`, `400` |
| `sampler_name` | Sampling algorithm | `'ddpm'`, `'ddim'` |
| `conditional` | Type of conditioning | `'class'`, `'none'` |
| `self_cond` | Self-conditioning type | `'latent'`, `'x'` |
| `b_scale` | Scaling factor for noise | `0.5`, `1.0` |
| `guidance` | Guidance scale for classifier-free guidance | `0.0` |

Sources: [configs/config_diffusion_base.py:162-192](), [configs/config_diffusion_cifar10d.py:30-33](), [configs/config_diffusion_cifar10d.py:56-65]()

## Architecture Variants

The diffusion model configurations support multiple architecture variants, with the two main ones being TransUNet and TAPE:

```mermaid
graph TD
    subgraph "Architecture Variants"
        ArchConfig["get_config(config_str)"]
        TransUNet["TransUNet\nResidual blocks + Self-attention"]
        TAPE["TAPE\nTransformer-based architecture"]
        
        ArchConfig --> TransUNet
        ArchConfig --> TAPE
        
        TransUNet --> TUParams["Parameters:\ndim, n_res_blocks,\nmhsa_resolutions, etc."]
        TAPE --> TapeParams["Parameters:\nlatent_slots, latent_dim,\ntape_dim, etc."]
    end
```

Sources: [configs/config_diffusion_base.py:33-81]()

### TransUNet Architecture Parameters

The TransUNet architecture combines residual blocks with self-attention mechanisms:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `arch_name` | Architecture identifier | `'transunet'` |
| `dim` | Base dimension for features | `128`, `256` |
| `n_res_blocks` | Number of residual blocks per stage | `'3,3,3'` |
| `ch_multipliers` | Channel multipliers per stage | `'1,2,2'` |
| `mhsa_resolutions` | Resolutions for multi-head self-attention | `'16,8'` |
| `transformer_blocks` | Number of transformer blocks | `0` |
| `per_head_dim` | Dimension per attention head | `64` |

Sources: [configs/config_diffusion_base.py:34-54](), [configs/config_diffusion_cifar10d.py:58-60]()

### TAPE Architecture Parameters

The TAPE architecture is a transformer-based architecture:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `arch_name` | Architecture identifier | `'tape'` |
| `num_layers` | Number of layers per stage | `'4,4,4,4'` |
| `latent_slots` | Number of latent slots | `32` |
| `latent_dim` | Dimension of latent representations | `256` |
| `tape_dim` | Dimension of tape features | `128` |
| `latent_mlp_ratio` | MLP expansion ratio for latents | `4` |
| `tape_mlp_ratio` | MLP expansion ratio for tape | `2` |
| `drop_path` | Drop path rate | `0.` |

Sources: [configs/config_diffusion_base.py:55-80]()

## Dataset Configuration

The configuration system includes predefined settings for various datasets:

```mermaid
classDiagram
    class DatasetConfig {
        name: str
        tfds_name: str
        train_split: str
        eval_split: str
        num_classes: int
        image_size: int
        batch_duplicates: int
        cache_dataset: bool
        cropping: str
        flipping: str
    }
    
    DatasetConfig -- CIFAR10 : includes
    DatasetConfig -- ImageNet : includes
    DatasetConfig -- MNIST : includes
    DatasetConfig -- Videos : includes
    
    class CIFAR10 {
        image_size: 32
        num_classes: 10
    }
    
    class ImageNet {
        image_size: 64
        num_classes: 1000
    }
    
    class MNIST {
        image_size: 28
        num_classes: 10
    }
    
    class Videos {
        seq_len: 16
    }
```

Sources: [configs/config_diffusion_base.py:83-146]()

| Dataset | Image Size | Classes | Features |
|---------|------------|---------|----------|
| MNIST | 28×28 | 10 | No flipping |
| CIFAR10 | 32×32 | 10 | Left-right flipping |
| ImageNet2012 | 64×64 | 1000 | Center cropping, left-right flipping |
| UCF101 | 64×64 | 101 | Video dataset with seq_len=16 |
| Kinetics600 | 64×64 | 600 | Video dataset with seq_len=16 |

Sources: [configs/config_diffusion_base.py:83-146]()

## Optimization and Training Configuration

The configuration includes parameters for optimization and training:

### Optimization Configuration

```mermaid
classDiagram
    class OptimizationConfig {
        optimizer: str
        learning_rate: float
        warmup_steps: int
        weight_decay: float
        global_clipnorm: float
        beta1: float
        beta2: float
        ema_decay: float
    }
```

Sources: [configs/config_diffusion_base.py:194-212]()

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `optimizer` | Optimization algorithm | `'lamb'`, `'adamw'` |
| `learning_rate` | Base learning rate | `1e-4` |
| `warmup_steps` | Steps for learning rate warmup | `5000`, `10000` |
| `weight_decay` | Weight decay coefficient | `0.` |
| `global_clipnorm` | Global gradient norm clipping | `1.0` |
| `ema_decay` | Exponential moving average decay | `0.9999` |

Sources: [configs/config_diffusion_base.py:194-212](), [configs/config_diffusion_cifar10d.py:45-52]()

### Training Configuration

```mermaid
classDiagram
    class TrainConfig {
        batch_size: int
        epochs: int
        steps: int
        checkpoint_epochs: int
        checkpoint_steps: int
        keep_checkpoint_max: int
    }
```

Sources: [configs/config_diffusion_base.py:214-222]()

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `batch_size` | Training batch size | `128`, `512` |
| `epochs` | Number of training epochs | `100` |
| `steps` | Number of training steps (if > 0) | `1_500_000` |
| `checkpoint_epochs` | Epochs between checkpoints | `40` |
| `checkpoint_steps` | Steps between checkpoints | `10000` |
| `keep_checkpoint_max` | Maximum checkpoints to keep | `20`, `100` |

Sources: [configs/config_diffusion_base.py:214-222](), [configs/config_diffusion_cifar10d.py:45-47]()

## Evaluation Configuration

The evaluation configuration specifies how models are evaluated:

```mermaid
classDiagram
    class EvalConfig {
        tag: str
        checkpoint_dir: str
        batch_size: int
        steps: int
    }
```

Sources: [configs/config_diffusion_base.py:224-229]()

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `tag` | Identifier for evaluation run | `'eval'`, `'ev_train_ddpm_cosine_i100'` |
| `batch_size` | Evaluation batch size | `64`, `80` |
| `steps` | Number of evaluation steps | `100`, `625` |
| `checkpoint_dir` | Directory for checkpoints | `''` |

Sources: [configs/config_diffusion_base.py:224-229](), [configs/config_diffusion_cifar10d.py:35-36]()

## Specialized Evaluation Configuration

The diffusion model configurations include functions to generate evaluation arguments for different sampling configurations:

```mermaid
flowchart TD
    subgraph "Evaluation Configuration Generator"
        EvalFunc["get_eval_args_and_tags()"]
        
        EvalFunc --> Split["Dataset Split\n(train/test)"]
        EvalFunc --> Sampler["Sampler\n(ddpm, ddim)"]
        EvalFunc --> Schedule["Schedule\n(cosine)"]
        EvalFunc --> Iterations["Iterations\n(100, 250, 400)"]
        
        Split & Sampler & Schedule & Iterations --> EvalTag["Evaluation Tag\n(e.g., ev_train_ddpm_cosine_i100)"]
    end
```

Sources: [configs/config_diffusion_cifar10d.py:71-92]()

For each combination of dataset split, sampler, schedule, and number of iterations, the `get_eval_args_and_tags` function generates evaluation arguments and a corresponding tag to identify the evaluation run.

## Customizing Diffusion Model Configurations

To create a custom diffusion model configuration:

1. Import the base configuration
2. Define dataset and architecture variant
3. Override specific parameters as needed
4. Define hyperparameter sweeps for experimentation

Example (based on CIFAR-10 configuration):

```python
from configs.config_diffusion_base import get_config as get_base_config

def get_config(config_str=None):
    # Initialize from base config with specific dataset and architecture
    config = get_base_config('custom_dataset,transunet')
    
    # Override model-specific parameters
    config.model.name = 'image_discrete_diffusion_model'
    config.model.b_scale = 1.0
    config.model.pred_type = 'x'
    config.model.conditional = 'class'
    
    # Custom optimization parameters
    config.optimization.ema_decay = 0.9999
    
    # Custom evaluation parameters
    config.eval.batch_size = 80
    
    return config
```

Sources: [configs/config_diffusion_cifar10d.py:26-37]()

## Relationship to the Overall System

```mermaid
flowchart TD
    subgraph "Pix2Seq Diffusion System"
        DiffConfig["Diffusion Model Configs\nconfig_diffusion_*.py"]
        
        DiffConfig --> Model["Model\nimage_diffusion_model\nimage_discrete_diffusion_model"]
        DiffConfig --> Dataset["Dataset\nCIFAR10, ImageNet, etc."]
        DiffConfig --> Train["Training Loop\nrun.py"]
        DiffConfig --> Eval["Evaluation\nrun.py with eval mode"]
        
        Model --> Arch["Architecture\nTransUNet, TAPE"]
        Model --> Sampler["Samplers\nDDPM, DDIM"]
        
        Train --> Checkpoint["Checkpoints"]
        Checkpoint --> Eval
        Eval --> Metrics["Metrics\nFID, IS, etc."]
    end
```

Sources: [configs/config_diffusion_base.py:24-236](), [configs/config_diffusion_cifar10d.py:26-92]()

The diffusion model configuration files are used by the `run.py` script to initialize models, datasets, and training/evaluation loops. The configuration parameters control all aspects of the diffusion models including architecture, training dynamics, and evaluation procedures.

---

# Page: Diffusion Models

# Diffusion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config_diffusion_cifar10d.py](configs/config_diffusion_cifar10d.py)
- [models/image_diffusion_model.py](models/image_diffusion_model.py)

</details>



## Overview

This document describes the diffusion model implementations in the Pix2Seq repository. Diffusion models are a class of generative models that learn to gradually denoise data from a random noise distribution. In this codebase, diffusion models are implemented for image generation tasks and are designed with a flexible architecture to support various model designs and training configurations.

The Pix2Seq repository provides two main types of diffusion models:
1. Image Diffusion Models - operating directly on image pixels
2. Image Token Diffusion Models - operating on tokenized image patches

Sources: [models/image_diffusion_model.py:30-260](), [models/image_diffusion_model.py:303-392]()

## Architecture Overview

The diffusion models in Pix2Seq follow the standard diffusion model paradigm with forward and reverse processes. The forward process gradually adds noise to the data, while the reverse process learns to denoise and recover the original data.

### Diffusion Process

```mermaid
flowchart LR
    subgraph "Forward Process (Training)"
        x0["x₀ (Original Image)"] -->|"Add Noise"| xt["xₜ (Noisy Image)"]
        n["Noise Sample"] -->|"Scheduler"| xt
        t["Time Step t"] -->|"Schedule"| xt
    end

    subgraph "Reverse Process (Inference)"
        xT["xₜ (Noisy Image)"] -->|"Denoise"| x0pred["x₀ (Predicted Image)"]
        trev["Time Step t"] -->|"Input"| Denoiser
        Denoiser -->|"Predict"| x0pred
        cond["Conditional Input (Optional)"] -->|"Guide"| Denoiser
    end

    x0 --> Train
    xt --> Train
    Train -->|"Update"| Denoiser["Denoiser Network"]
    Denoiser --> xT
```

Sources: [models/image_diffusion_model.py:198-233](), [models/image_diffusion_model.py:165-197]()

### Model Components

```mermaid
classDiagram
    class Model {
        +sample_shape
        +scheduler
        +denoiser
        +denoiser_ema
        +noise_denoise()
        +denoise()
        +sample()
        +compute_loss()
    }
    
    class ModelT {
        +images2tokens()
        +tokens2images()
    }
    
    class Scheduler {
        +add_noise()
        +generate()
    }
    
    class TransUNet {
        +call()
    }
    
    class ImageTapeDenoiser {
        +call()
    }
    
    class FITDenoiser {
        +call()
    }
    
    class Trainer {
        +compute_loss()
        +train_step()
    }
    
    Model <|-- ModelT : extends
    Model --> Scheduler : uses
    Model --> TransUNet : may use
    Model --> ImageTapeDenoiser : may use
    ModelT --> FITDenoiser : may use
    Model <-- Trainer : trains
```

Sources: [models/image_diffusion_model.py:30-247](), [models/image_diffusion_model.py:303-390](), [models/image_diffusion_model.py:262-301]()

## Image Diffusion Model

The standard image diffusion model (`image_diffusion_model`) operates directly on image pixels. It supports multiple denoiser network architectures, including TransUNet and Tape-based architectures.

### Key Features:

1. **Flexible Architectures**: Supports TransUNet and Tape-based denoiser architectures
2. **Prediction Types**: Can predict either the denoised image directly (`x`) or the added noise (`eps`)
3. **Conditional Generation**: Supports class-conditional and text-conditional generation
4. **Self-Conditioning**: Implements various self-conditioning strategies to improve sample quality
5. **EMA Parameter Updates**: Uses Exponential Moving Average of parameters for better sampling stability

### Model Initialization and Configuration

The model is initialized with a configuration object that specifies the dataset properties, architecture, and diffusion process parameters:

```python
# Example initialization
model = Model(config)  # Where config contains model and dataset specifications
```

Key configuration parameters include:
- `train_schedule`: Defines the noise schedule for the forward process
- `arch_name`: Architecture to use ('transunet' or 'tape')
- `conditional`: Type of conditioning ('class', 'text', or 'none')
- `pred_type`: What the model predicts ('x' for direct image prediction or 'eps' for noise prediction)
- `self_cond`: Self-conditioning strategy to use

Sources: [models/image_diffusion_model.py:30-111](), [configs/config_diffusion_cifar10d.py:26-37]()

## Image Token Diffusion Model

The image token diffusion model (`image_token_diffusion_model`) operates on tokenized patches of the image rather than directly on pixels. This approach is inspired by the success of Vision Transformers, which operate on image patches.

### Key Differences from Standard Diffusion Model:

1. **Tokenization**: Images are first tokenized into patches before processing
2. **Architecture**: Uses FIT (Feature Interaction Transformer) architecture
3. **Structured Representation**: Organizes image tokens into groups for more efficient processing
4. **Reconstruction**: Includes methods to convert between token and image representations

### Tokenization Process

```mermaid
flowchart LR
    img["Input Image"]
    -->|"images2tokens"| tokens["Image Tokens
    [num_groups, tokens_per_group, channels]"]
    
    tokens -->|"Processing"| processed["Processed Tokens"]
    
    processed -->|"tokens2images"| output["Output Image"]
    
    subgraph "Tokenization Details"
        direction TB
        original["Original Image
        [H, W, 3]"]
        -->|"Split"| subimages["Sub-images
        [sqrt(G), sqrt(G), h, w, 3]"]
        -->|"Patch"| patched["Patched Sub-images
        [sqrt(G), sqrt(G), h/p, w/p, p*p*3]"]
        -->|"Flatten"| flattened["Tokens
        [G, h*w/p², p²*3]"]
    end
```

Sources: [models/image_diffusion_model.py:303-392](), [models/image_diffusion_model.py:362-373]()

## Diffusion Process Implementation

The diffusion process consists of a forward process (adding noise) and a reverse process (denoising). The implementation in Pix2Seq handles both processes with careful attention to numerical stability and optimization.

### Forward Process (Noise Addition)

The `noise_denoise` method handles the forward diffusion process:

1. Scale the input images from [0,1] to [-scale,scale] range
2. Sample a timestep t (or use provided timestep)
3. Add noise according to the diffusion schedule
4. Apply self-conditioning if configured
5. Pass the noisy images through the denoiser
6. Compute predictions for the denoised image or noise

### Reverse Process (Sampling)

The `sample` method implements the reverse diffusion process:

1. Start with random noise (or partially noised image)
2. Iteratively denoise the image using the trained model
3. Apply self-conditioning to improve sample quality
4. Apply classifier guidance if conditional generation is used
5. Convert the final denoised samples to the appropriate range

Sources: [models/image_diffusion_model.py:165-197](), [models/image_diffusion_model.py:198-233]()

## Training and Evaluation

### Training Process

The `Trainer` class handles the training of diffusion models with the following key features:

1. **Loss Computation**: Supports different loss types based on the prediction type
2. **EMA Updates**: Updates an Exponential Moving Average of the model weights for stable sampling
3. **Conditional Training**: Handles class-conditional and text-conditional training
4. **Self-Conditioning**: Implements various self-conditioning strategies during training

```mermaid
flowchart TB
    input["Input Batch (images, labels)"]
    -->|"Scale to [-scale, scale]"| scaled
    
    scaled["Scaled Images"]
    -->|"Add Noise"| noised["Noised Images"]
    
    noised -->|"Self-Condition (optional)"| cond["Self-Conditioned Input"]
    
    cond -->|"Denoiser Network"| pred["Predictions"]
    
    pred -->|"Compute Loss"| loss["Diffusion Loss"]
    
    loss -->|"Backprop"| update["Update Parameters"]
    
    update -->|"EMA Update"| ema["Update EMA Parameters"]
```

Sources: [models/image_diffusion_model.py:262-301](), [models/image_diffusion_model.py:234-248]()

### Evaluation and Sampling

Evaluation is performed by sampling from the trained model and measuring the quality of the generated samples. The sampling process supports different algorithms:

1. **DDPM**: Denoising Diffusion Probabilistic Models - the original sampling method
2. **DDIM**: Denoising Diffusion Implicit Models - faster sampling with fewer steps

Key parameters for sampling include:
- `iterations`: Number of denoising steps (more steps = better quality but slower)
- `method`: Sampling algorithm to use ('ddpm' or 'ddim')
- `infer_schedule`: Schedule for the reverse process (e.g., 'cosine')
- `guidance`: Strength of classifier guidance for conditional generation

Sources: [models/image_diffusion_model.py:165-197](), [configs/config_diffusion_cifar10d.py:71-92]()

## Configuration System

Diffusion models in Pix2Seq are highly configurable through a comprehensive configuration system. The example configuration for CIFAR-10 demonstrates the key parameters that can be adjusted.

### Key Configuration Categories

| Category | Description | Example Parameters |
|----------|-------------|-------------------|
| Model Architecture | Defines the denoiser network | `arch_name`: 'transunet', 'tape', or 'fit' |
| Diffusion Process | Controls noise schedule and params | `train_schedule`, `total_time_steps`, `b_scale` |
| Network Structure | Defines network dimensions and depth | `dim`, `n_res_blocks`, `latent_dim` |
| Training | Controls training parameters | `self_cond`, `udrop`, `pred_type` |
| Sampling | Defines inference parameters | `sampler_name`, `infer_schedule`, `infer_iterations` |
| Conditioning | Controls conditional generation | `conditional`, `cond_dropout` |

### Example Configuration

The CIFAR-10 configuration demonstrates setting up a discrete diffusion model with the TransUNet architecture:

```python
# Key components of the CIFAR-10 configuration
model.name = 'image_discrete_diffusion_model'
model.b_scale = 1.0  # Scaling factor for image values
model.pred_type = 'x'  # Predict the denoised image directly
model.conditional = 'class'  # Class-conditional generation
```

Sources: [configs/config_diffusion_cifar10d.py:26-37](), [configs/config_diffusion_cifar10d.py:42-66]()

## Supported Architectures

The diffusion models in Pix2Seq support multiple denoiser architectures, each with different characteristics:

### TransUNet

A hybrid architecture combining Transformer and U-Net designs:
- Image is processed through a series of downsampling and upsampling blocks
- Transformer blocks at certain resolutions for global context
- Residual connections for stable training
- Configurable depth and width

### Tape (Image Tape Denoiser)

A Transformer-based architecture:
- Processes the image as a sequence of patches
- Uses a latent space with cross-attention to image features
- Supports time conditioning and self-conditioning
- Configurable attention mechanisms and layer depths

### FIT (Feature Interaction Transformer)

Used primarily for the token-based diffusion model:
- Processes groups of image tokens
- Uses cross-attention between tokens and latent variables
- Supports conditional generation
- Configurable attention mechanisms

Sources: [models/image_diffusion_model.py:44-73](), [models/image_diffusion_model.py:73-106](), [models/image_diffusion_model.py:324-351]()

## Conclusion

The diffusion models in Pix2Seq provide a flexible framework for image generation tasks. By supporting multiple architectures and configuration options, they can be adapted to various domains and requirements. The implementation includes both standard image diffusion and token-based diffusion approaches, enabling different trade-offs between quality and computational efficiency.

Key strengths of the implementation include:
1. Support for multiple architectures
2. Flexible conditioning mechanisms
3. Self-conditioning for improved sample quality
4. Comprehensive configuration system
5. EMA parameter updates for stable sampling

For information about specific configurations for diffusion models, refer to [Diffusion Model Configs](#4.2).

---

# Page: Image Diffusion

# Image Diffusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config_diffusion_cifar10d.py](configs/config_diffusion_cifar10d.py)
- [configs/config_diffusion_imagenet64.py](configs/config_diffusion_imagenet64.py)
- [models/image_diffusion_model.py](models/image_diffusion_model.py)

</details>



## Purpose and Scope

This document details the image diffusion models implemented in the Pix2Seq repository. It covers the model architecture, training process, inference capabilities, and configuration options. For information about discrete diffusion or panoptic diffusion, see [Panoptic Diffusion](#5.2).

## Overview

Image diffusion models in Pix2Seq generate images by gradually denoising a random noise tensor. These models follow the denoising diffusion probabilistic model (DDPM) framework, where the model learns to reverse a forward diffusion process that incrementally adds noise to images.

```mermaid
flowchart LR
    subgraph Forward["Forward Process (Fixed)"]
        direction LR
        x0["Original Image (x₀)"] --> x1["x₁"] --> x2["x₂"] --> xdot["..."] --> xT["Pure Noise (xₜ)"]
    end
    subgraph Reverse["Reverse Process (Learned)"]
        direction RL
        xT2["Pure Noise (xₜ)"] --> xdot2["..."] --> x22["x₂"] --> x12["x₁"] --> x02["Generated Image (x₀)"]
    end
    
    Forward -..-> Reverse
    style Forward fill:none,stroke:black
    style Reverse fill:none,stroke:black
```

Sources: [models/image_diffusion_model.py:33-357]()

## Model Architecture

The image diffusion models in Pix2Seq are implemented as denoising networks that take a noisy image and a timestep as input and output a prediction of either the original clean image or the added noise.

```mermaid
graph TD
    subgraph ImageDiffusionModel["Image Diffusion Model"]
        Input["Noisy Image Input"] --> Denoiser
        TimeStep["Time Step (γ)"] --> Denoiser
        CondInfo["Conditional Info (Optional)"] --> Denoiser
        Denoiser --> Output["Clean Image or Noise Prediction"]
    end
    
    subgraph Architectures["Available Architectures"]
        TransUNet["TransUNet"]
        TAPE["Image TAPE Denoiser"]
        FIT["FIT Denoiser (for tokenized images)"]
    end
    
    Denoiser --> Architectures
    style ImageDiffusionModel fill:none,stroke:black
    style Architectures fill:none,stroke:black
```

Sources: [models/image_diffusion_model.py:33-109](), [models/image_diffusion_model.py:144-163]()

### Denoising Architectures

The Pix2Seq image diffusion implementation supports multiple denoising architectures:

| Architecture | Description | Use Case |
|--------------|-------------|----------|
| TransUNet | Transformer-based UNet architecture | General image generation |
| TAPE | "Tape" architecture with latent slots and read-write attention | Advanced image generation |
| FIT | Feature Interaction Transformer | Used for tokenized image diffusion |

The architecture is selected via configuration and instantiated in the model constructor.

Sources: [models/image_diffusion_model.py:44-73](), [models/image_diffusion_model.py:73-105](), [models/image_diffusion_model.py:324-349]()

### Conditional Generation

The model supports conditional image generation based on class labels or text, allowing the generation process to be guided by external information.

```mermaid
flowchart LR
    subgraph ConditionalGeneration["Conditional Generation"]
        Input["Noisy Image"] --> Denoiser["Denoiser Network"]
        TimeStep["Timestep γ"] --> Denoiser
        Condition["Class Label/Text"] --> CondProc["Conditional Processing"]
        CondProc --> Denoiser
        Denoiser --> Output["Denoised Output"]
    end
    
    style ConditionalGeneration fill:none,stroke:black
```

Sources: [models/image_diffusion_model.py:118-142](), [models/image_diffusion_model.py:165-197]()

### Self-Conditioning

The model implements self-conditioning, where a preliminary denoising step provides additional context to the final denoising operation. This can help generate more coherent images.

```mermaid
flowchart TD
    subgraph SelfConditioning["Self-Conditioning Process"]
        NoisyImage["Noisy Image"] --> PreDenoise["Preliminary Denoising"]
        PreDenoise --> Estimate["Estimate x₀ or ε"]
        NoisyImage --> Concat["Concatenate Features"]
        Estimate --> Concat
        Concat --> FinalDenoise["Final Denoising"]
        FinalDenoise --> Output["Predicted x₀ or ε"]
    end
    
    style SelfConditioning fill:none,stroke:black
```

Sources: [models/image_diffusion_model.py:204-233]()

## Training Process

### Noise and Denoising Loop

During training, the model adds noise to clean images according to a predefined schedule and then learns to denoise these images.

```mermaid
flowchart LR
    subgraph TrainingLoop["Training Loop"]
        Image["Clean Image"] --> Noiser["Add Noise"]
        Noiser --> NoisyImage["Noisy Image"]
        NoisyImage --> Denoiser["Denoiser Network"]
        TimeStep["Random Timestep"] --> Noiser
        TimeStep --> Denoiser
        Denoiser --> Prediction["Prediction (x₀ or ε)"]
        Prediction --> Loss["Compute Loss"]
        Target["Original Clean Image or Noise"] --> Loss
        Loss --> Backprop["Backpropagation"]
    end
    
    style TrainingLoop fill:none,stroke:black
```

Sources: [models/image_diffusion_model.py:199-233](), [models/image_diffusion_model.py:235-248](), [models/image_diffusion_model.py:250-260]()

### EMA Updates

The model maintains an Exponential Moving Average (EMA) version of the denoiser weights, which is used during inference for better sampling stability.

```mermaid
flowchart LR
    subgraph EMAUpdate["EMA Weight Update"]
        SrcVars["Source Variables"] --> EMACalc["Calculate EMA"]
        DstVars["EMA Variables"] --> EMACalc
        EMARatio["EMA Decay Rate"] --> EMACalc
        EMACalc --> UpdatedVars["Updated EMA Variables"]
    end
    
    style EMAUpdate fill:none,stroke:black
```

Sources: [models/image_diffusion_model.py:272-300]()

## Inference and Sampling

### Sampling Methods

The model supports multiple sampling methods for generating images:

| Method | Description |
|--------|-------------|
| DDPM | Standard diffusion probabilistic model sampling |
| DDIM | Denoising Diffusion Implicit Models for faster sampling |

The sampling process gradually transforms random noise into a coherent image, guided by the learned denoising process.

```mermaid
flowchart TD
    subgraph SamplingProcess["Sampling Process"]
        Noise["Random Noise"] --> Schedule["Sampling Schedule"]
        Schedule --> IterativeDenoising["Iterative Denoising Steps"]
        IterativeDenoising --> Generated["Generated Image"]
        Condition["Optional Conditioning"] --> IterativeDenoising
    end
    
    style SamplingProcess fill:none,stroke:black
```

Sources: [models/image_diffusion_model.py:165-197]()

## Configuration System

The image diffusion models are highly configurable, with options for architecture, training, and sampling.

### Architecture Configuration

```mermaid
classDiagram
    class ImageDiffusionConfig {
        +name: "image_diffusion_model"
        +b_scale: float
        +pred_type: "x"|"eps"|"x_softmax_xent"
        +conditional: "none"|"class"|"text"
        +arch_name: "transunet"|"tape"|"fit"
        +self_cond: "none"|"x"|"eps"|"latent"
        +time_scaling: string
        +normalize_noisy_input: boolean
    }
    
    class TransUNetConfig {
        +dim: int
        +n_res_blocks: string
        +ch_multipliers: string
        +kernel_sizes: string
        +drop_path: float
        +udrop: float
    }
    
    class TapeConfig {
        +num_layers: string
        +latent_slots: int
        +latent_dim: int
        +tape_dim: int
        +patch_size: int
        +latent_pos_encoding: string
        +tape_pos_encoding: string
    }
    
    ImageDiffusionConfig --> TransUNetConfig
    ImageDiffusionConfig --> TapeConfig
```

Sources: [configs/config_diffusion_cifar10d.py:26-37](), [configs/config_diffusion_imagenet64.py:28-42]()

### Example Configuration Options

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| `name` | Model name | `"image_diffusion_model"`, `"image_token_diffusion_model"` |
| `b_scale` | Scale factor for data normalization | `1.0` |
| `pred_type` | Prediction type | `"x"`, `"eps"`, `"x_softmax_xent"` |
| `conditional` | Type of conditioning | `"none"`, `"class"`, `"text"` |
| `self_cond` | Self-conditioning method | `"none"`, `"x"`, `"eps"`, `"latent"` |
| `train_schedule` | Noise schedule for training | `"simple_linear"` |
| `infer_schedule` | Noise schedule for inference | `"cosine"` |

Sources: [configs/config_diffusion_cifar10d.py:26-37](), [configs/config_diffusion_imagenet64.py:28-42]()

## Integration with Pix2Seq Framework

The image diffusion model is integrated into the broader Pix2Seq framework, following the same model registry and training patterns.

```mermaid
flowchart TD
    subgraph Pix2SeqFramework["Pix2Seq Framework"]
        ModelRegistry["Model Registry"] --> ImageDiffusionModel["Image Diffusion Model"]
        TrainerRegistry["Trainer Registry"] --> DiffusionTrainer["Diffusion Trainer"]
        DiffusionTrainer --> ImageDiffusionModel
        Config["Configuration System"] --> ImageDiffusionModel
    end
    
    style Pix2SeqFramework fill:none,stroke:black
```

Sources: [models/image_diffusion_model.py:30-31](), [models/image_diffusion_model.py:262-300]()

## Usage Examples

### Model Instantiation and Training

The image diffusion model is registered with the model registry and can be instantiated via the configuration system:

```
# Example configuration for CIFAR-10
config = get_config()
model = Model(config)  # This creates an image diffusion model
```

For training:
```
trainer = Trainer(config)
trainer.train_step(examples, tasks, strategy)  # Performs a training step
```

Sources: [models/image_diffusion_model.py:30-31](), [models/image_diffusion_model.py:262-270]()

### Generating Images

Images can be generated using the `sample` method:

```
# Generate 100 samples with 250 diffusion steps
samples, _ = model.sample(num_samples=100, iterations=250, method='ddpm')
```

For conditional generation:
```
# Generate images conditioned on class labels
samples, _ = model.sample(num_samples=100, iterations=250, method='ddpm', labels=class_labels)
```

Sources: [models/image_diffusion_model.py:165-197](), [models/image_diffusion_model.py:375-377]()

## Conclusion

The image diffusion implementation in Pix2Seq provides a flexible framework for generating images using diffusion models. It supports different architectures, conditioning mechanisms, and sampling methods, making it adaptable to various image generation tasks.

---

# Page: Panoptic Diffusion

# Panoptic Diffusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/config_diffusion_panoptic_base.py](configs/config_diffusion_panoptic_base.py)
- [configs/config_diffusion_panoptic_image.py](configs/config_diffusion_panoptic_image.py)
- [configs/config_diffusion_panoptic_video.py](configs/config_diffusion_panoptic_video.py)

</details>



## Purpose and Scope

This document describes the Panoptic Diffusion model in the Pix2Seq repository, a diffusion-based approach for panoptic segmentation tasks. Panoptic segmentation combines instance segmentation (identifying individual object instances) and semantic segmentation (labeling each pixel with a class), producing a comprehensive scene understanding. The Pix2Seq implementation supports both image and video panoptic segmentation through specialized configuration files and model components.

For information about general image diffusion models in Pix2Seq, see [Image Diffusion](#5.1).

## Overview

Panoptic Diffusion adapts diffusion models to the task of panoptic segmentation by modeling the gradual denoising process that transforms random noise into detailed segmentation masks. The system supports both still images and video sequences, with specialized architectures to handle temporal consistency in video segmentation.

```mermaid
flowchart TD
    subgraph "Input Processing"
        Input["Input Image/Video"] --> Preprocess["Preprocessing/Augmentation"]
    end
    
    subgraph "Encoder"
        Preprocess --> Backbone["Backbone Network\n(ResNet)"]
        Backbone --> Features["Image Features"]
    end
    
    subgraph "Diffusion Process"
        Features --> Conditional["Conditional Input"]
        NoiseSchedule["Noise Schedule\n(cosine)"] --> NoisyTarget["Noisy Target Mask"]
        Conditional --> DiffModel["Diffusion Model\n(TransUNet/Transformer)"]
        NoisyTarget --> DiffModel
        DiffModel --> PredictedNoise["Predicted Noise"]
    end
    
    subgraph "Output Processing"
        PredictedNoise --> Sampling["Sampling Process\n(DDIM)"]
        Sampling --> MaskOutput["Panoptic Segmentation Mask"]
    end
```

Sources: [configs/config_diffusion_panoptic_base.py:173-199](), [configs/config_diffusion_panoptic_image.py:44-46]()

## Architecture Components

The Panoptic Diffusion system consists of several key components that work together to generate high-quality segmentation masks:

```mermaid
classDiagram
    class PanopticDiffusionModel {
        +name: "panoptic_diffusion"
        +train_schedule: "cosine" 
        +infer_schedule: "cosine"
        +pred_type: "x_softmax_xent"
        +conditional: "cat+attn"
        +msize: tuple
        +image_size: tuple
    }
    
    class EncoderComponent {
        +arch_name: str
        +frozen_backbone: bool
        +enc_fuse: "pyramid_merge"
        +enc_fuse_dim: int
    }
    
    class DecoderComponent {
        +arch_name: "transunet"/"transformer"/"tape"
        +dim: int
        +transformer_dim: int
        +transformer_blocks: int
        +outp_softmax_groups: int
    }
    
    class DiffusionProcess {
        +total_time_steps: float
        +sampler: "ddim"
        +iterations: int
        +noise_std: float
        +self_cond: str
    }
    
    class Task {
        +name: "panoptic_segmentation"/"video_panoptic_segmentation"
        +image_size: tuple
        +n_bits_label: int
        +max_instances_per_image: int
    }
    
    PanopticDiffusionModel --> EncoderComponent
    PanopticDiffusionModel --> DecoderComponent
    PanopticDiffusionModel --> DiffusionProcess
    PanopticDiffusionModel ..> Task
```

Sources: [configs/config_diffusion_panoptic_base.py:172-216](), [configs/config_diffusion_panoptic_image.py:44-52](), [configs/config_diffusion_panoptic_video.py:54-67]()

### Encoder Architectures

The Panoptic Diffusion model uses a ResNet-based encoder by default (specified as 'resnet-c' in the configurations), which extracts features from the input image or video frames. The encoder architecture can be configured through the `encoder_variant` parameter.

Key features of the encoder:
- Feature fusion through pyramid merging (`enc_fuse: 'pyramid_merge'`)
- Configurable fusion dimension (`enc_fuse_dim: 256`) 
- Optional backbone freezing for transfer learning (`frozen_backbone: False`)

Sources: [configs/config_diffusion_panoptic_base.py:31-35](), [configs/config_diffusion_panoptic_base.py:210-215]()

### Decoder Architectures

The model supports multiple decoder architectures, primarily:

1. **TransUNet**: A combination of transformers and U-Net architecture, particularly effective for segmentation tasks.
2. **Transformer**: A standard transformer-based decoder.
3. **TAPE**: Transformer-based architecture with additional features.

The default and most common choice is TransUNet, which is configured in the files as follows:

```mermaid
flowchart TD
    subgraph "TransUNet Decoder"
        Input["Input Features"] --> InitConv["Initial Convolution\n(in_kernel_size: 1)"]
        InitConv --> Downsampling["Downsampling Blocks\n(n_res_blocks: '1,1,1,1')\n(ch_multipliers: '1,1,2,2')"]
        Downsampling --> TransformerBlocks["Transformer Blocks\n(transformer_blocks: 6)\n(transformer_dim: 512)"]
        TransformerBlocks --> Upsampling["Upsampling Blocks"]
        Upsampling --> OutputConv["Output Convolution\n(out_kernel_size: 1)"]
        OutputConv --> Output["Output Mask"]
    end
```

Sources: [configs/config_diffusion_panoptic_base.py:68-86](), [configs/config_diffusion_panoptic_video.py:74-81]()

### Diffusion Process

The diffusion process is the core of the model, gradually transforming noise into a structured segmentation mask. It uses:

1. Cosine noise schedule for both training and inference
2. DDIM sampler for efficient sampling during inference
3. Configurable number of sampling iterations (typically 20-100)

The model predicts the denoised mask using a softmax cross-entropy objective (`pred_type: 'x_softmax_xent'`).

Sources: [configs/config_diffusion_panoptic_base.py:174-199](), [configs/config_diffusion_panoptic_image.py:45-52]()

## Configuration System

The configuration system for Panoptic Diffusion is structured hierarchically:

1. **Base Configuration** (`config_diffusion_panoptic_base.py`): Defines the core parameters for all panoptic diffusion models
2. **Task-specific Configurations**:
   - `config_diffusion_panoptic_image.py`: Specializes the base config for image panoptic segmentation
   - `config_diffusion_panoptic_video.py`: Adapts the base config for video panoptic segmentation with temporal consistency

This structure allows for easy customization while maintaining a consistent base architecture.

### Key Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model.name` | Model identifier | `'panoptic_diffusion'` |
| `model.train_schedule` | Noise schedule for training | `'cosine'` |
| `model.infer_schedule` | Noise schedule for inference | `'cosine'` |
| `model.pred_type` | Type of prediction output | `'x_softmax_xent'` |
| `model.sampler` | Sampling algorithm | `'ddim'` |
| `model.iterations` | Number of sampling steps during inference | `100` (image), `20` (video eval) |
| `model.conditional` | How conditional information is incorporated | `'cat+attn'` |
| `decoder.arch_name` | Decoder architecture | `'transunet'` |
| `task.name` | Task identifier | `'panoptic_segmentation'` or `'video_panoptic_segmentation'` |
| `task.max_instances_per_image` | Maximum number of object instances | `101` (image), `256` (video) |

Sources: [configs/config_diffusion_panoptic_base.py:161-250](), [configs/config_diffusion_panoptic_image.py:44-52](), [configs/config_diffusion_panoptic_video.py:54-100]()

## Image vs. Video Panoptic Diffusion

The system supports both image and video panoptic segmentation, with specialized configurations for each:

### Image Panoptic Diffusion

- Configured in `config_diffusion_panoptic_image.py`
- Default resolution: 1024×1024 input, 512×512 mask output
- Task name: `'panoptic_segmentation'`
- Uses COCO panoptic segmentation dataset by default

Sources: [configs/config_diffusion_panoptic_image.py:23-24](), [configs/config_diffusion_panoptic_image.py:44-45]()

### Video Panoptic Diffusion

- Configured in `config_diffusion_panoptic_video.py`
- Supports different datasets with different resolutions:
  - KITTI-STEP: 384×1248 input, 192×624 mask
  - DAVIS: 512×1024 input, 256×512 mask
- Task name: `'video_panoptic_segmentation'`
- Additional video-specific parameters:
  - `proceeding_frames`: Specifies which previous frames to use (`'-2,-1'`)
  - `frames_dropout`: Rate at which frames are dropped during training (`0.1-0.2`)
  - `max_num_frames`: Maximum number of frames in a sequence (`100-105`)

```mermaid
flowchart LR
    subgraph "Video Panoptic Diffusion"
        Input["Input Video Frames"] --> FrameFeatures["Frame Feature Extraction"]
        PreviousFrames["Previous Frame Masks\n(proceeding_frames: '-2,-1')"] --> TemporalConsistency["Temporal Consistency Module"]
        FrameFeatures --> TemporalConsistency
        TemporalConsistency --> DiffusionModel["Diffusion Model"]
        DiffusionModel --> SequentialMasks["Sequential Panoptic Masks"]
    end
```

Sources: [configs/config_diffusion_panoptic_video.py:34-42](), [configs/config_diffusion_panoptic_video.py:90-97]()

## Training and Evaluation

The training and evaluation processes for Panoptic Diffusion are configured with the following key parameters:

### Training Configuration

| Parameter | Image Model | Video Model |
|-----------|------------|------------|
| `batch_size` | 16-512 (resolution dependent) | 32 |
| `learning_rate` | 1e-5 to 1e-4 | 1e-5 to 3e-5 |
| `epochs` | 15-800 | N/A (uses steps) |
| `steps` | N/A (uses epochs) | 50,000 |
| `checkpoint_epochs/steps` | 1-10 epochs | 1,000 steps |
| `learning_rate_schedule` | `'linear'` | `'linear'` |

Sources: [configs/config_diffusion_panoptic_image.py:98-123](), [configs/config_diffusion_panoptic_video.py:107-123]()

### Evaluation Configuration

For evaluation, the model uses:
- DDIM sampler with configurable number of iterations (typically 20 for efficiency)
- Batch sizes of 2-8 depending on resolution
- Various time-step discretization factors (`td` parameter)
- Minimum pixel thresholds for instance consideration

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        LoadModel["Load Trained Model"] --> PrepareData["Prepare Evaluation Data"]
        PrepareData --> ConfigureSampling["Configure Sampling\n(iterations: 20)\n(sampler: 'ddim')"]
        ConfigureSampling --> GenerateMasks["Generate Segmentation Masks"]
        GenerateMasks --> ComputeMetrics["Compute Metrics\n(PQ, SQ, RQ for images)\n(STQ for video)"]
    end
```

Sources: [configs/config_diffusion_panoptic_image.py:127-154](), [configs/config_diffusion_panoptic_video.py:100-101]()

## Implementation Details

### Task Configuration

The task configuration specifies details about how the panoptic segmentation task is handled:

- For image panoptic segmentation:
  - Uses 16-bit labels for storing instance and class information
  - Supports up to 101 instances per image
  - Random object ordering during training

- For video panoptic segmentation:
  - Also uses 16-bit labels
  - Supports up to 256 instances per image (including id 0)
  - Object shuffling during training
  - Uses proceeding frames to maintain temporal consistency

Sources: [configs/config_diffusion_panoptic_base.py:113-151]()

### Data Processing Transforms

The system applies different transforms for training and evaluation:

- Training transforms include:
  - Random scaling and cropping
  - Color jittering (configurable strength)
  - Normalization

- Evaluation transforms are simpler:
  - Resizing to target dimensions
  - Normalization

These transforms are applied to both the input images and the target panoptic masks.

Sources: [configs/config_diffusion_panoptic_base.py:264-267](), [configs/config_diffusion_panoptic_video.py:49-52]()

## Conclusion

Panoptic Diffusion in Pix2Seq presents a unified approach to image and video panoptic segmentation using diffusion models. By leveraging the power of diffusion processes with specialized architectures like TransUNet, the system achieves high-quality segmentation results while maintaining a flexible and configurable framework.

The modular design allows for easy adaptation to different datasets, resolutions, and tasks, making it a powerful tool for advanced computer vision applications that require detailed scene understanding.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This guide is intended for developers who want to extend or modify the Pix2Seq codebase. It provides detailed information about the system architecture, key components, and development patterns to help you understand and contribute to the project. For information about using pre-trained models or running inference, see [Getting Started](#2). For details on specific tasks like object detection, see [Core Components](#3).

## Development Environment Setup

To set up your development environment for Pix2Seq:

1. Clone the repository:
   ```bash
   git clone https://github.com/google-research/pix2seq.git
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Download COCO annotations (if working with COCO datasets):
   ```bash
   annotations_dir=/tmp/coco_annotations
   mkdir -p $annotations_dir
   wget https://storage.googleapis.com/pix2seq/multi_task/data/coco/json/*.json -P $annotations_dir
   ```

Sources: [README.md:72-87]()

## Codebase Architecture Overview

The Pix2Seq codebase follows a modular structure with clear separation of concerns.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Core Components"
        model["Model Classes"]
        task["Task Classes"]
        dataset["Dataset Classes"]
        arch["Architecture Components"]
        config["Configuration System"]
        utils["Utility Functions"]
    end
    
    subgraph "Entry Points"
        run["run.py - Main Orchestrator"]
    end
    
    subgraph "Development Workflow"
        extend["Extend Existing Code"]
        add_task["Add New Task"]
        add_model["Add New Model"]
        add_dataset["Add New Dataset"]
    end
    
    run --> model
    run --> task
    run --> dataset
    model --> arch
    task --> model
    dataset --> task
    config --> model
    config --> task
    config --> dataset
    utils --> model
    utils --> task
    utils --> dataset
    
    extend --> add_task
    extend --> add_model
    extend --> add_dataset
```

Sources: [README.md:3-4]()

### Key Abstractions and Classes

```mermaid
classDiagram
    class Model {
        +__init__(config)
        +call(images, seq, training)
        +infer(images, prompt_seq, encoded)
    }
    
    class Task {
        +__init__(config)
        +preprocess_single(example, batch_duplicates)
        +preprocess_batched(examples, training)
        +infer(model, outputs)
        +postprocess_tpu(examples, pred_seq)
        +postprocess_cpu(outputs)
    }
    
    class Trainer {
        +__init__(config)
        +train_step(examples, tasks, strategy)
        +compute_loss(processed_outputs)
    }
    
    class DatasetBuilder {
        +load(split, training)
        +get_dataset(split, training, global_batch_size)
    }
    
    Model <|-- EncoderDecoderModel
    Task <|-- ObjectDetectionTask
    Task <|-- InstanceSegmentationTask
    Task <|-- KeypointDetectionTask
    Task <|-- CaptioningTask
    Trainer <|-- ARTrainer
    Trainer <|-- DiffusionTrainer
```

Sources: [README.md:13-21]()

## Core Development Patterns

### Model Implementation

Models in Pix2Seq follow a common pattern with encoder-decoder architectures:

```mermaid
flowchart LR
    subgraph "Model Architecture"
        direction TB
        input["Input Images"] --> encoder["Encoder"]
        encoder --> features["Image Features"]
        features --> decoder["Decoder"]
        prompt["Prompt Sequence"] --> decoder
        decoder --> output["Output Sequence"]
    end
    
    subgraph "Encoder Types"
        vit["Vision Transformer (ViT)"]
        resnet["ResNet Transformer"]
        fit["Feature Interaction Transformer (FIT)"]
    end
    
    subgraph "Decoder Types"
        ar["Autoregressive Decoder"]
        diffusion["Diffusion Decoder"]
    end
    
    encoder --- vit
    encoder --- resnet
    encoder --- fit
    
    decoder --- ar
    decoder --- diffusion
```

Sources: [README.md:13-16]()

To implement a new model:

1. Create a new class extending the base `Model` class
2. Implement the required methods (`__init__`, `call`, `infer`)
3. Register your model in the configuration system

### Task Implementation

Tasks define how to process data and generate sequences. Each task follows this pattern:

```mermaid
sequenceDiagram
    participant Dataset as Dataset
    participant Task as Task
    participant Model as Model
    participant Evaluation as Evaluation
    
    Dataset->>Task: raw_examples
    Task->>Task: preprocess_single(examples)
    Task->>Task: preprocess_batched(examples, training)
    Task->>Model: processed_examples
    Model->>Task: output_sequences
    Task->>Task: postprocess_tpu(examples, pred_seq)
    Task->>Task: postprocess_cpu(outputs)
    Task->>Evaluation: final_predictions
```

Sources: [README.md:118-146]()

To implement a new task:

1. Create a new task class that inherits from the base `Task` class
2. Implement the required methods:
   - `preprocess_single`: Process individual examples
   - `preprocess_batched`: Process batch examples
   - `infer`: Run inference using the model
   - `postprocess_tpu/postprocess_cpu`: Post-process model outputs

### Configuration System

The configuration system is central to Pix2Seq, allowing flexible definition of models, tasks, and training parameters.

```mermaid
flowchart TD
    subgraph "Configuration Structure"
        config["Config"]
        model_config["model: dict"]
        dataset_config["dataset: dict"]
        task_config["task: dict"]
        train_config["train: dict"]
        eval_config["eval: dict"]
        optimization_config["optimization: dict"]
    end
    
    config --> model_config
    config --> dataset_config
    config --> task_config
    config --> train_config
    config --> eval_config
    config --> optimization_config
    
    model_config --> model_name["name"]
    model_config --> encoder["encoder_variant"]
    model_config --> image_size["image_size"]
    model_config --> vocab_size["vocab_size"]
    
    task_config --> task_name["name"]
    task_config --> quant_bins["quantization_bins"]
    task_config --> max_instances["max_instances_per_image"]
```

Sources: [README.md:96-99]()

## Utility Functions

Pix2Seq provides a rich set of utility functions to make development easier.

### Image Processing Utilities

| Function | Description | File Location |
|----------|-------------|---------------|
| `images2patches` | Extract patches from images at multiple resolutions | [utils.py:95-114]() |
| `patches2images` | Convert patches back to images | [utils.py:117-132]() |
| `extract_patches` | Extract patches with specific ordering | [utils.py:135-157]() |
| `tokens2images` | Convert tokens back to images | [utils.py:160-168]() |
| `split_image_into_sub_images` | Split images into sub-images | [utils.py:171-186]() |

### Quantization Utilities

| Function | Description | File Location |
|----------|-------------|---------------|
| `quantize` | Quantize coordinates to discrete bins | [utils.py:283-287]() |
| `dequantize` | Dequantize discrete tokens back to coordinates | [utils.py:290-294]() |
| `int2bits` | Convert integers to bit representations | [utils.py:79-86]() |
| `bits2int` | Convert bits back to integers | [utils.py:88-92]() |

### Tensor Operations

| Function | Description | File Location |
|----------|-------------|---------------|
| `flatten_batch_dims` | Merge first few dimensions of a tensor | [utils.py:48-61]() |
| `flatten_non_batch_dims` | Merge last few dimensions of a tensor | [utils.py:64-76]() |
| `shape_as_list` | Get tensor shape as a list with dynamic dimensions | [utils.py:263-270]() |
| `pad_to_max_len` | Pad tensor to maximum length on a dimension | [utils.py:273-280]() |
| `tile_along_batch` | Tile tensor in the batch dimension | [utils.py:251-260]() |

Sources: [utils.py:16-542]()

## Distribution Strategy and Training

Pix2Seq supports distributed training on both TPUs and GPUs.

### Building Distribution Strategy

```mermaid
flowchart TD
    subgraph "Distribution Strategy"
        strategy["build_strategy()"]
        check_tpu{"use_tpu?"}
        tpu["TPUStrategy"]
        gpu["MirroredStrategy"]
    end
    
    strategy --> check_tpu
    check_tpu -- "Yes" --> tpu
    check_tpu -- "No" --> gpu
    
    tpu --> tpu_initialize["initialize_tpu_system()"]
    gpu --> cross_device["Configure cross_device_ops"]
```

The `build_strategy` function in [utils.py:398-417]() creates the appropriate distribution strategy:

- For TPUs: Creates a `TPUStrategy` with proper TPU initialization
- For GPUs: Creates a `MirroredStrategy` with configurable cross-device operations

If you encounter NCCL errors during training, you can modify the `cross_device_ops` parameter to use alternative reduction strategies.

Sources: [utils.py:398-417](), [README.md:91-92]()

## Extending the Framework

### Adding a New Task

To add a new task to the Pix2Seq framework:

1. Create a new task class in the `tasks/` directory
2. Implement the required Task interface methods
3. Define a configuration for your task in `configs/`
4. Update the task factory to register your new task

```mermaid
flowchart TD
    subgraph "Task Implementation Steps"
        create_class["1. Create Task Class"]
        implement_methods["2. Implement Required Methods"]
        create_config["3. Create Task Configuration"]
        register_task["4. Register Task"]
    end
    
    create_class --> task_class["YourTaskClass(Task)"]
    implement_methods --> preprocess["preprocess_single/batched"]
    implement_methods --> infer["infer"]
    implement_methods --> postprocess["postprocess_tpu/cpu"]
    create_config --> config_file["configs/your_task_config.py"]
    register_task --> factory["task_factory.py"]
```

### Adding a New Model Architecture

To add a new model architecture:

1. Create a new model class in the `models/` directory
2. Implement the required Model interface methods
3. Add architecture components in `architectures/` as needed
4. Define a configuration for your model
5. Register the model in the model factory

```mermaid
flowchart TD
    subgraph "Model Implementation Steps"
        create_model["1. Create Model Class"]
        implement_model_methods["2. Implement Required Methods"]
        add_components["3. Add Architecture Components"]
        create_model_config["4. Create Model Configuration"]
        register_model["5. Register Model"]
    end
    
    create_model --> model_class["YourModel(Model)"]
    implement_model_methods --> call["call()"]
    implement_model_methods --> infer["infer()"]
    add_components --> arch_components["architectures/your_components.py"]
    create_model_config --> model_config["configs/your_model_config.py"]
    register_model --> model_factory["model_factory.py"]
```

## Checkpoint Management

Pix2Seq provides utilities for managing model checkpoints.

### Restoring from Checkpoints

The `restore_from_checkpoint` function in [utils.py:344-369]() handles restoring model variables from checkpoints:

```python
latest_ckpt, checkpoint, verify_restored = restore_from_checkpoint(
    model_dir=config.model_dir,
    except_partial=True,
    model=model,
    optimizer=optimizer,
    global_step=global_step
)
```

For verifying checkpoint restoration, use the `check_checkpoint_restored` function:

```python
strict_verifiers, loose_verifiers = check_checkpoint_restored(
    [verify_restored], [optional_verifier]
)
```

Sources: [utils.py:344-395](), [README.md:89-90]()

## Tips for Efficient Development

1. **Run in eager mode for debugging**:
   - Use `--run_eagerly=True` when executing `run.py` for interactive debugging

2. **Start with small datasets and models**:
   - Reduce the batch size and use smaller models during development
   - Use a subset of the dataset by limiting steps with `--config.train.steps=N`

3. **Use TensorBoard for monitoring**:
   - Set up TensorBoard with `tensorboard --logdir=/path/to/model_dir`
   - Visualize training metrics, evaluation results, and model predictions

4. **Optimize distribution strategy**:
   - If training fails due to NCCL errors, try different `cross_device_ops` in `build_strategy`
   - Options include `HierarchicalCopyAllReduce` and `ReductionToOneDevice`

5. **Pre-download checkpoints**:
   - If cloud access is slow, download checkpoints locally with `gsutil cp -r gs://cloud_folder local_folder`
   - Update `pretrained_ckpt` in the config file accordingly

Sources: [README.md:91-92](), [README.md:101-104](), [README.md:89-90]()

## Common Development Workflows

### Training a Model with Custom Configuration

1. Create or modify a configuration file in the `configs/` directory
2. Set the required parameters for your model, task, dataset, and training
3. Run training with:
   ```bash
   python3 run.py --mode=train \
       --model_dir=/path/to/model_dir \
       --config=configs/your_config.py \
       --config.train.batch_size=32 \
       --config.optimization.learning_rate=3e-5
   ```

### Evaluating a Model

1. Ensure your configuration is correct for evaluation
2. Run evaluation with:
   ```bash
   python3 run.py --mode=eval \
       --model_dir=/path/to/model_dir \
       --config=configs/your_config.py \
       --config.eval.batch_size=40
   ```

Sources: [README.md:93-114]()

## Debugging and Performance Analysis

Pix2Seq provides several utilities for debugging and analyzing model performance:

1. **Parameter Counting**:
   - Use `count_params(model)` from [utils.py:449-460]() to count parameters in your model

2. **Configuration Logging**:
   - The `get_and_log_config` function logs the configuration to both terminal and a file
   - Configuration is saved as JSON in the model directory

3. **TPU/GPU Topology Information**:
   - When using TPUs, topology information is logged during initialization
   - For GPUs, the number of replicas is logged

Sources: [utils.py:398-417](), [utils.py:449-460](), [utils.py:473-489]()

---

This Developer Guide provides an overview of the key components and development patterns in the Pix2Seq codebase. For more detailed information about specific components, refer to the corresponding wiki pages such as [Model Architecture](#3.1), [Tasks](#3.2), or [Configuration System](#4).

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



The Pix2Seq repository contains a comprehensive set of utility functions that provide essential support operations for the core architecture. This page documents these utilities, primarily located in the `utils.py` file, which serve as important building blocks for implementing the sequence-based approach to vision tasks.

This document focuses on developer-oriented utility functions. For information about metrics and evaluation functions, see [Metrics and Evaluation](#6.2).

## Overview of Utility Categories

The utility functions in Pix2Seq can be categorized into several functional groups that support different aspects of the system:

```mermaid
flowchart TD
    subgraph util["Utility Functions (utils.py)"]
        tensor["Tensor Manipulation"]
        image["Image Processing"]
        convert["Data Conversion"]
        checkpoint["Checkpoint Management"]
        training["Training & Evaluation"]
        misc["Miscellaneous"]
    end

    tensor -->|"supports"| model["Model Operations"]
    image -->|"enables"| vision["Vision Processing"]
    convert -->|"facilitates"| seq["Sequence Generation"]
    checkpoint -->|"manages"| ckpt["Model Persistence"]
    training -->|"configures"| train["Training Loop"]
    misc -->|"assists"| all["General Operations"]
```

Sources: [utils.py:16-542]()

## Tensor Manipulation Utilities

These utilities help manipulate tensor shapes and dimensions, which is essential for the various transformations required in the encoder-decoder architecture.

### Shape Manipulation Functions

```mermaid
classDiagram
    class "tensor_utils" {
        flatten_batch_dims(t, out_rank)
        flatten_non_batch_dims(t, out_rank)
        tile_along_batch(t, factor)
        shape_as_list(t)
        pad_to_max_len(data, max_len, dim, padding_token)
        reduce_non_leading_dims(x, reduce_op, keepdims)
    }
    
    class "tf.Tensor" {
        shape
        dtype
    }
    
    "tensor_utils" --> "tf.Tensor" : manipulates
```

Key functions:

- **`flatten_batch_dims`**: Merges first few dimensions to achieve the desired output rank
  - Usage: Reshaping tensors when processing batches through the model
  - Parameters: tensor and target output rank
  
- **`flatten_non_batch_dims`**: Merges last few dimensions to achieve the desired output rank
  - Usage: Reshaping feature dimensions after processing
  - Parameters: tensor and target output rank

- **`shape_as_list`**: Converts tensor shape to a list, handling both static and dynamic dimensions
  - Usage: Used extensively throughout the codebase to get tensor shapes
  - Parameters: input tensor

- **`pad_to_max_len`**: Pads a tensor to a maximum length along a specified dimension
  - Usage: Ensuring sequences have consistent length for batch processing
  - Parameters: data tensor, max length, dimension to pad, padding token value

Sources: [utils.py:48-280]()

## Image Processing Utilities

Image processing utilities are core to Pix2Seq's functionality, enabling the transformation between image data and sequence representations.

### Image-to-Sequence Transformation Flow

```mermaid
flowchart LR
    image["Input Image"] --> patches["Image Patches"]
    patches --> tokens["Token Sequences"]
    tokens --> subimg["Sub-image Tokens"]
    subimg --> output["Output Sequences"]
    
    subgraph functions["Image Processing Functions"]
        direction TB
        extract["extract_patches()"]
        img2patch["images2patches()"]
        patch2img["patches2images()"]
        split["split_image_into_sub_images()"]
        combine["combine_sub_images()"]
        img2sub["images2subimages2tokens()"]
        tokens2img["tokens2images()"]
        token2sub["tokens2subimages2images()"]
    end
    
    image -.-> extract & img2patch & split
    patches -.-> patch2img
    split -.-> combine & img2sub
    tokens -.-> tokens2img & token2sub
```

Key functions:

- **`extract_patches`**: Extracts patches from images with different ordering options
  - Usage: Converting image data into patch-based tokens
  - Parameters: images, patch size, patch ordering (default or snake)

- **`images2patches`**: Extracts patches at multiple resolutions
  - Usage: Multi-scale feature extraction
  - Parameters: images, patch size, dividers for multiple resolutions, spatial flag

- **`patches2images`**: Converts patches back to images
  - Usage: Reconstruction from patch representations
  - Parameters: list of patches, patch size

- **`images2subimages2tokens`**: Splits images into sub-images and returns them as patch tokens
  - Usage: Processing large images by dividing them into manageable pieces
  - Parameters: images, sub-image size, patch size

- **`colorize`**: Converts grayscale images to colored images using a colormap
  - Usage: Visualization of single-channel outputs like masks or heatmaps
  - Parameters: images, value range, colormap

Sources: [utils.py:95-515]()

## Data Conversion Utilities

These utilities handle data type conversion, quantization, and coordinate transformations that are essential for processing sequence-based representations of visual data.

### Quantization and Coordinate Processing

```mermaid
flowchart TD
    subgraph "Coordinate Processing"
        scale["scale_points()"]
        yx2xy["yx2xy()"]
        preserve["preserve_reserved_tokens()"]
        replace["replace_reserved_tokens()"]
    end
    
    subgraph "Quantization Functions"
        quantize["quantize()"]
        dequantize["dequantize()"]
        int2bits["int2bits()"]
        bits2int["bits2int()"]
    end
    
    coords["Coordinates [0,1]"] --> quantize
    quantize --> discrete["Discrete Tokens"]
    discrete --> dequantize
    dequantize --> coords
    
    numbers["Integer Values"] --> int2bits
    int2bits --> bits["Bit Representation"]
    bits --> bits2int
    bits2int --> numbers
    
    points["Point Coordinates"] --> scale
    scale --> scaled["Scaled Coordinates"]
    
    points --> preserve
    preserve --> preserved["Coordinates with Reserved Tokens"]
```

Key functions:

- **`quantize`**: Quantizes normalized coordinates in [0, 1] to discrete bins
  - Usage: Converting continuous coordinates to discrete tokens
  - Parameters: coordinates, number of bins

- **`dequantize`**: Converts discrete tokens back to normalized coordinates
  - Usage: Converting tokens back to coordinates during inference
  - Parameters: boxes, number of bins

- **`int2bits`** and **`bits2int`**: Convert between integers and their bit representations
  - Usage: Efficient binary encoding of integers
  - Parameters: value to convert, bit length/output data type

- **`scale_points`**: Scales point coordinates
  - Usage: Adjusting coordinates when resizing images or changing coordinate systems
  - Parameters: points (in y,x format), scale factors

Sources: [utils.py:79-341]()

## Checkpoint and Training Utilities

These utilities support training, evaluation, and model checkpoint operations.

### Checkpoint Management Flow

```mermaid
flowchart TD
    subgraph "Checkpoint Management"
        restore["restore_from_checkpoint()"]
        check["check_checkpoint_restored()"]
    end
    
    subgraph "Training Configuration"
        train_steps["get_train_steps()"]
        eval_steps["get_eval_steps()"]
        ckpt_steps["get_checkpoint_steps()"]
        build["build_strategy()"]
        count["count_params()"]
    end
    
    model_dir["Model Directory"] --> restore
    restore --> checkpoint["Checkpoint Object"]
    checkpoint --> check
    check --> verified["Verified Restoration"]
    
    dataset["Dataset Object"] --> train_steps & eval_steps & ckpt_steps
    train_steps --> steps["Training Steps"]
    eval_steps --> esteps["Evaluation Steps"]
    ckpt_steps --> csteps["Checkpoint Steps"]
    
    use_tpu["Use TPU Flag"] --> build
    build --> strategy["Distribution Strategy"]
```

Key functions:

- **`restore_from_checkpoint`**: Restores model weights from a checkpoint
  - Usage: Loading pre-trained models or resuming training
  - Parameters: model directory, whether to allow partial restoration, Checkpoint constructor arguments

- **`check_checkpoint_restored`**: Verifies proper restoration from checkpoint
  - Usage: Ensuring models are correctly loaded before training/inference
  - Parameters: strict and loose verification functions

- **`build_strategy`**: Builds a distribution strategy for training
  - Usage: Setting up TPU or GPU-based distributed training
  - Parameters: whether to use TPU, TPU master address

- **`get_train_steps`**, **`get_eval_steps`**, **`get_checkpoint_steps`**: Calculate appropriate steps for training phases
  - Usage: Determining iteration counts for training loops
  - Parameters: dataset, steps/epochs configuration, batch size

Sources: [utils.py:344-446]()

## Miscellaneous Utilities

Additional helper functions that support various operations throughout the codebase.

### Configuration and Parallel Processing

```mermaid
flowchart LR
    subgraph "Config Management"
        get_config["get_and_log_config()"]
    end
    
    subgraph "Parallel Processing"
        run_parallel["run_in_parallel()"]
        copy_dir["copy_dir()"]
    end
    
    subgraph "Data Structures"
        json_serial["json_serializable()"]
        merge_dict["merge_list_of_dict()"]
    end
    
    config["Config Object"] --> get_config
    get_config --> logged["Logged Config"]
    get_config --> saved["Saved Config File"]
    
    fns["Function List"] --> run_parallel
    run_parallel --> executed["Executed Functions"]
    
    source["Source Directory"] --> copy_dir
    copy_dir --> destination["Destination Directory"]
    
    val["Value"] --> json_serial
    json_serial --> is_serializable["Is JSON Serializable?"]
    
    list_dict["List of Dictionaries"] --> merge_dict
    merge_dict --> merged["Merged Dictionary"]
```

Key functions:

- **`get_and_log_config`**: Logs configuration and saves it to the model directory
  - Usage: Recording experiment configuration for reproducibility
  - Parameters: config object, model directory, training flag

- **`run_in_parallel`**: Executes a list of functions in parallel using ThreadPoolExecutor
  - Usage: Parallel processing for IO-bound operations
  - Parameters: list of functions to execute

- **`copy_dir`**: Copies files from source to destination directory in parallel
  - Usage: Efficiently copying checkpoint files or datasets
  - Parameters: source and destination directory paths

- **`json_serializable`**: Checks if a value can be serialized to JSON
  - Usage: Validating configuration values before serialization
  - Parameters: value to check

- **`merge_list_of_dict`**: Merges a list of dictionaries with shared keys
  - Usage: Combining results from multiple batches or processing steps
  - Parameters: list of dictionaries to merge

Sources: [utils.py:36-542]()

## Common Utility Usage Patterns

The utility functions in Pix2Seq are typically used in specific patterns across the codebase:

| Utility Category | Common Usage Patterns |
|------------------|------------------------|
| Tensor Manipulation | - Shape transformation before/after model processing<br>- Batch dimension handling for distributed training<br>- Padding sequences to consistent lengths |
| Image Processing | - Converting between image and sequence representations<br>- Patch extraction for vision transformer processing<br>- Sub-image processing for large images |
| Data Conversion | - Quantizing coordinates for sequence generation<br>- Converting between different coordinate formats<br>- Handling special tokens in sequences |
| Checkpoint Management | - Loading pre-trained models<br>- Resuming training from checkpoints<br>- Configuring distributed training strategies |
| Miscellaneous | - Configuration management<br>- Parallel processing for efficiency<br>- Dictionary and JSON operations |

Sources: [utils.py:16-542]()

## Integration with Core Pix2Seq Architecture

The utility functions are integrated throughout the Pix2Seq architecture, supporting key operations in models, tasks, and training loops.

```mermaid
flowchart TD
    subgraph "Pix2Seq Architecture"
        encoder["Encoder"]
        decoder["Decoder"]
        tasks["Task Implementations"]
        training["Training Loop"]
    end
    
    subgraph "Utility Functions"
        tensor["Tensor Utilities"]
        image["Image Utilities"]
        convert["Conversion Utilities"]
        checkpoint["Checkpoint Utilities"]
        misc["Miscellaneous Utilities"]
    end
    
    encoder --> image
    encoder --> tensor
    
    decoder --> tensor
    decoder --> convert
    
    tasks --> image
    tasks --> convert
    tasks --> tensor
    
    training --> checkpoint
    training --> misc
    
    image --> convert
```

Sources: [utils.py:16-542]()

The utility functions in Pix2Seq provide a foundation for the system's implementation, enabling the core functionality of treating vision tasks as sequence generation problems. Understanding these utilities is essential for developers looking to extend or modify the codebase.

---

# Page: Metrics and Evaluation

# Metrics and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metrics/segmentation_and_tracking_quality.py](metrics/segmentation_and_tracking_quality.py)
- [metrics/vps_metrics.py](metrics/vps_metrics.py)

</details>



This document describes the metrics and evaluation systems used in the Pix2Seq framework. It focuses on how evaluation metrics are implemented, computed, and reported for various computer vision tasks, particularly for video panoptic segmentation.

## Overview of Evaluation in Pix2Seq

Pix2Seq supports evaluation for various vision tasks by implementing task-specific metrics. The primary metrics implementation currently available is the Segmentation and Tracking Quality (STQ) metric for video panoptic segmentation tasks.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        MetricRegistry["metric_registry.MetricRegistry"]
        STQMetric["STQMetric"]
        STQuality["STQuality"]
        
        MetricRegistry --> |"registers"| STQMetric
        STQMetric --> |"uses"| STQuality
    end
    
    subgraph "Evaluation Process"
        Predictions["Model Predictions"]
        GroundTruth["Ground Truth Data"]
        MetricComputation["Metric Computation"]
        Results["Evaluation Results"]
        
        Predictions --> MetricComputation
        GroundTruth --> MetricComputation
        MetricComputation --> Results
    end
    
    subgraph "Usage in Training Loop"
        TrainingLoop["Training Loop"]
        CheckpointSaving["Checkpoint Saving"]
        Evaluation["Evaluation Step"]
        
        TrainingLoop --> CheckpointSaving
        CheckpointSaving --> Evaluation
        Evaluation --> TrainingLoop
    end
    
    MetricComputation --> STQMetric
```

Sources: [metrics/vps_metrics.py:231-252](), [metrics/segmentation_and_tracking_quality.py:67-104]()

## Metric Registry System

Pix2Seq implements a metric registry system that allows for registration and retrieval of different metric implementations. This architecture makes it easy to add new metrics while keeping the system modular.

```mermaid
classDiagram
    class MetricRegistry {
        +register(name)
        +get_metric(name)
    }
    
    class STQMetric {
        +__init__(config)
        +reset_states()
        +record_prediction(predictions, video_name, frame_ids, step)
        +result(step)
    }
    
    class STQuality {
        +__init__(num_classes, things_list, ignore_label, max_instances_per_category, offset)
        +update_state(y_true, y_pred, sequence_id, weights)
        +merge_state(metrics)
        +result()
        +reset_states()
    }
    
    MetricRegistry --> STQMetric : registers
    STQMetric --> STQuality : uses
```

Sources: [metrics/vps_metrics.py:231-252]()

## Segmentation and Tracking Quality (STQ) Metric

The STQ metric is designed for evaluating video panoptic segmentation performance. It measures both the semantic segmentation quality and the tracking consistency across video frames.

### Components of STQ

STQ is the geometric mean of two components:

1. **Association Quality (AQ)**: Measures the quality of track ID assignment for "thing" classes (objects that can be counted)
2. **Segmentation Quality (IoU)**: Measures semantic segmentation accuracy using the Intersection over Union metric

```mermaid
flowchart TD
    subgraph "STQ Metric Components"
        STQ["STQ = √(AQ × IoU)"]
        AQ["Association Quality (AQ)"]
        IoU["Segmentation Quality (IoU)"]
        
        AQ --> STQ
        IoU --> STQ
    end
    
    subgraph "AQ Calculation"
        ObjectTracks["Object Tracks"]
        TrackConsistency["Track ID Consistency"]
        WeightedIoU["Weighted IoU Measure"]
        
        ObjectTracks --> TrackConsistency
        TrackConsistency --> WeightedIoU
        WeightedIoU --> AQ
    end
    
    subgraph "IoU Calculation"
        SemanticPrediction["Semantic Segmentation Prediction"]
        SemanticGroundTruth["Semantic Segmentation Ground Truth"]
        ClasswiseIoU["Class-wise IoU"]
        MeanIoU["Mean IoU"]
        
        SemanticPrediction --> ClasswiseIoU
        SemanticGroundTruth --> ClasswiseIoU
        ClasswiseIoU --> MeanIoU
        MeanIoU --> IoU
    end
```

Sources: [metrics/segmentation_and_tracking_quality.py:67-104](), [metrics/segmentation_and_tracking_quality.py:261-351]()

### STQ Implementation Details

The STQ implementation provides two main classes:

1. **STQuality**: Core implementation that manages accumulation of statistics and computation of STQ metric
2. **STQMetric**: Wrapper class that handles integration with the Pix2Seq evaluation system

#### Key STQuality Methods

- `update_state()`: Accumulates segmentation and tracking statistics for each prediction
- `result()`: Computes final STQ, AQ, and IoU scores
- `merge_state()`: Combines metrics from multiple instances (useful for distributed evaluation)
- `reset_states()`: Clears accumulated statistics

#### STQMetric Functionality

- `record_prediction()`: Records model predictions for evaluation
- `result()`: Triggers evaluation and returns metrics
- `reset_states()`: Resets the evaluation state
- `_write_predictions()`: Writes predictions to disk for visualization

Sources: [metrics/segmentation_and_tracking_quality.py:135-230](), [metrics/vps_metrics.py:284-322]()

## Panoptic Segmentation Representation

Panoptic segmentation combines semantic segmentation (what) and instance segmentation (which). In the Pix2Seq evaluation system, panoptic maps are represented using a specific encoding format.

### Panoptic Map Encoding

```mermaid
flowchart LR
    subgraph "Panoptic Encoding"
        semantic["Semantic Label\n(Class ID)"]
        instance["Instance ID"]
        panoptic["Panoptic ID = semantic × divisor + instance"]
        
        semantic --> panoptic
        instance --> panoptic
    end
    
    subgraph "RGB Format Storage"
        panopticMap["Panoptic Map"]
        rgbImage["RGB Image\nR: semantic\nG: instance_1\nB: instance_2"]
        
        panopticMap --> |"encode"| rgbImage
        rgbImage --> |"decode"| panopticMap
    end
```

Sources: [metrics/vps_metrics.py:78-101](), [metrics/vps_metrics.py:103-111]()

## Evaluation Workflow

The evaluation process in Pix2Seq follows these steps:

1. Initialize the appropriate metric objects
2. Process model predictions and ground truth labels
3. Record predictions for evaluation
4. Compute metrics and return results
5. (Optional) Save visualizations of results

```mermaid
sequenceDiagram
    participant Model as "Pix2Seq Model"
    participant Processor as "Prediction Processor"
    participant STQMetric as "STQMetric"
    participant STQuality as "STQuality"
    participant Visualizer as "Result Visualizer"
    
    Model->>Processor: Generate predictions
    Processor->>STQMetric: record_prediction(predictions)
    STQMetric->>STQMetric: _write_predictions()
    Note over STQMetric: Store predictions in temp directory
    
    loop For each video sequence
        STQMetric->>STQuality: update_state(y_true, y_pred)
        STQuality->>STQuality: Update confusion matrices
        STQuality->>STQuality: Update instance tracking stats
    end
    
    STQMetric->>STQQuality: result()
    STQQuality->>STQQuality: Compute AQ, IoU, STQ
    STQQuality-->>STQMetric: Return metrics
    
    STQMetric->>Visualizer: _write_visualizations()
    Visualizer->>Visualizer: Generate visualizations
```

Sources: [metrics/vps_metrics.py:324-369]()

## Visualization of Results

The evaluation system includes functionality to visualize predictions and evaluation results. This includes:

1. Semantic map visualization
2. Instance map visualization
3. Saving results as CSV files

The visualization process converts internal representations to RGB images for better interpretability:

| Visualization Type | Description | Implementation |
|------------------|-------------|----------------|
| Semantic Map | Visualization of class labels using a color palette | `_visualize_id_map` with `_SEMANTIC_PALETTE` |
| Instance Map | Visualization of instance IDs using a different color palette | `_visualize_id_map` with `_INSTANCE_PALETTE` |
| Results CSV | Global and per-sequence metrics saved as CSV files | Written in `_evaluate` method |

Sources: [metrics/vps_metrics.py:271-282](), [metrics/vps_metrics.py:325-361]()

## Using Metrics in Custom Implementations

To use the STQ metric in a custom implementation:

1. Initialize the STQMetric with appropriate configuration
2. For each prediction, call `record_prediction` with the model output
3. After all predictions, call `result` to get the final metrics

Example workflow:

```mermaid
flowchart TD
    Init["Initialize STQMetric\nwith configuration"]
    RecordPred["record_prediction(preds, video_name, frame_ids, step)"]
    GetResult["result(step)"]
    UseResults["Use metric results\nfor model selection/reporting"]
    
    Init --> RecordPred
    RecordPred --> GetResult
    GetResult --> UseResults
```

Sources: [metrics/vps_metrics.py:232-252](), [metrics/vps_metrics.py:365-369]()

## Integration with Training Loop

Metrics are typically used during the evaluation phase of training to assess model performance. The evaluation results can be used to:

1. Select the best checkpoint
2. Monitor training progress
3. Compare different model configurations
4. Generate performance reports

Sources: [metrics/vps_metrics.py:365-369]()