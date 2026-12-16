<!-- source: DeepWiki mcp.deepwiki.com · repo vikhyat/moondream · page 6 Finetuning · fetched 2026-11-26 -->

# Finetuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [moondream/eval/waste_detection.py](moondream/eval/waste_detection.py)
- [moondream/finetune/README.md](moondream/finetune/README.md)
- [moondream/finetune/__init__.py](moondream/finetune/__init__.py)
- [moondream/finetune/finetune_region.py](moondream/finetune/finetune_region.py)
- [moondream/finetune/finetune_text.py](moondream/finetune/finetune_text.py)

</details>



This document covers the finetuning capabilities of the Moondream system, which allows adaptation of pre-trained models for specific tasks and domains. The finetuning system supports two primary modes: text encoder finetuning for improved image description and question answering, and region encoder finetuning for object detection and spatial understanding tasks.

For information about model evaluation after finetuning, see [Model Evaluation](#5). For details about the core model architecture being finetuned, see [Core Architecture](#2).

## System Overview

The finetuning system operates on the pre-trained `MoondreamModel` by selectively training specific components while keeping others frozen. The system supports two distinct finetuning pathways that can be executed independently.

```mermaid
graph TB
    subgraph "Input Models and Data"
        BASEMODEL["model.safetensors<br/>(Base Model)"]
        DOCCIDATA["DocciDataset<br/>(google/docci)"]
        WASTEDATA["WasteDetection<br/>(moondream/waste_detection)"]
    end
    
    subgraph "Finetuning Orchestration"
        TEXTFT["finetune_text.py"]
        REGIONFT["finetune_region.py"]
        CONFIG["MoondreamConfig"]
        WEIGHTS["load_weights_into_model"]
    end
    
    subgraph "Core Model Components"
        MODEL["MoondreamModel"]
        TEXTENC["model.text<br/>(Text Encoder)"]
        REGIONENC["model.region<br/>(Region Encoder)"]
        VISIONENC["model.vision<br/>(Vision Encoder)"]
    end
    
    subgraph "Training Infrastructure"
        WANDB["Weights & Biases<br/>(wandb)"]
        OPTIM["AdamW/AdamW8bit<br/>(Optimizers)"]
        SCHED["lr_schedule<br/>(Learning Rate)"]
        LOSS["text_loss / region_loss"]
    end
    
    subgraph "Output"
        FINETUNED["*.safetensors<br/>(Finetuned Model)"]
        EVAL["Evaluation Scripts"]
    end
    
    BASEMODEL --> WEIGHTS
    WEIGHTS --> MODEL
    CONFIG --> MODEL
    
    DOCCIDATA --> TEXTFT
    WASTEDATA --> REGIONFT
    
    TEXTFT --> TEXTENC
    REGIONFT --> REGIONENC
    
    MODEL --> TEXTENC
    MODEL --> REGIONENC
    MODEL --> VISIONENC
    
    TEXTFT --> WANDB
    REGIONFT --> WANDB
    TEXTFT --> OPTIM
    REGIONFT --> OPTIM
    
    OPTIM --> SCHED
    TEXTFT --> LOSS
    REGIONFT --> LOSS
    
    TEXTFT --> FINETUNED
    REGIONFT --> FINETUNED
    FINETUNED --> EVAL
    
    style TEXTFT fill:#ffeeee
    style REGIONFT fill:#eeffee
    style MODEL fill:#eeeeff
```

Sources: [moondream/finetune/finetune_text.py:1-164](), [moondream/finetune/finetune_region.py:1-265](), [moondream/finetune/README.md:1-112]()

## Training Infrastructure Components

The finetuning system utilizes a common infrastructure for both text and region encoder training, built around several key components that handle optimization, monitoring, and model persistence.

```mermaid
graph TD
    subgraph "Optimization Layer"
        ADAMW8["AdamW8bit<br/>bitsandbytes.optim"]
        ADAMW["AdamW<br/>bitsandbytes.optim"]
        LRSCHED["lr_schedule<br/>(Cosine with Warmup)"]
        GRADACCUM["Gradient Accumulation<br/>(GRAD_ACCUM_STEPS)"]
    end
    
    subgraph "Monitoring and Logging"
        WANDBINIT["wandb.init<br/>(project='moondream-ft')"]
        WANDBLOG["wandb.log<br/>(loss/train, lr)"]
        TQDM["tqdm<br/>(Progress Tracking)"]
    end
    
    subgraph "Model Persistence"
        SAFETENSOR["save_file<br/>(safetensors.torch)"]
        STATEDICT["model.state_dict()"]
        MODELPATH["MODEL_PATH<br/>(Input Model)"]
        LOADWEIGHTS["load_weights_into_model"]
    end
    
    subgraph "Device Management"
        CUDA["torch.cuda.is_available()"]
        MPS["torch.backends.mps.is_available()"]
        DEVICE["torch.set_default_device"]
    end
    
    MODELPATH --> LOADWEIGHTS
    LOADWEIGHTS --> STATEDICT
    
    ADAMW8 --> LRSCHED
    ADAMW --> LRSCHED
    LRSCHED --> GRADACCUM
    
    WANDBINIT --> WANDBLOG
    GRADACCUM --> TQDM
    GRADACCUM --> WANDBLOG
    
    STATEDICT --> SAFETENSOR
    
    CUDA --> DEVICE
    MPS --> DEVICE
    
    style ADAMW8 fill:#ffeeee
    style ADAMW fill:#eeffee
    style WANDBINIT fill:#eeeeff
```

Sources: [moondream/finetune/finetune_text.py:73-99](), [moondream/finetune/finetune_region.py:105-131](), [moondream/finetune/finetune_text.py:26-31](), [moondream/finetune/finetune_region.py:30-35]()

## Text Encoder Finetuning

Text encoder finetuning adapts the language modeling capabilities of `MoondreamModel` for improved image description tasks. The process uses the `DocciDataset` and focuses on training only the text encoder parameters while keeping vision components frozen.

### Text Finetuning Pipeline

```mermaid
graph TD
    subgraph "Data Processing"
        DOCCI["DocciDataset<br/>(google/docci)"]
        SAMPLE["sample['image']<br/>sample['description']"]
        QAFORMAT["Question-Answer Format<br/>('Describe this image')"]
    end
    
    subgraph "Embedding Generation"
        IMGENC["model._run_vision_encoder<br/>(Image Embedding)"]
        BOSEMB["text_encoder<br/>(BOS Token)"]
        QEMB["text_encoder<br/>(Question Embedding)"]
        AEMB["text_encoder<br/>(Answer Embedding)"]
    end
    
    subgraph "Loss Computation"
        INPUTSEMB["torch.cat<br/>(inputs_embeds)"]
        HIDDEN["_produce_hidden<br/>(Hidden States)"]
        LMHEAD["_lm_head<br/>(Language Model Head)"]
        TEXTLOSS["text_loss<br/>(CrossEntropyLoss)"]
    end
    
    subgraph "Training Loop"
        BACKWARD["loss.backward()"]
        OPTIMIZER["AdamW8bit<br/>(Text Parameters Only)"]
        LRUPDATE["lr_schedule<br/>(Learning Rate Update)"]
    end
    
    DOCCI --> SAMPLE
    SAMPLE --> QAFORMAT
    
    SAMPLE --> IMGENC
    QAFORMAT --> BOSEMB
    QAFORMAT --> QEMB
    QAFORMAT --> AEMB
    
    IMGENC --> INPUTSEMB
    BOSEMB --> INPUTSEMB
    QEMB --> INPUTSEMB
    AEMB --> INPUTSEMB
    
    INPUTSEMB --> HIDDEN
    HIDDEN --> LMHEAD
    LMHEAD --> TEXTLOSS
    
    TEXTLOSS --> BACKWARD
    BACKWARD --> OPTIMIZER
    OPTIMIZER --> LRUPDATE
    
    style TEXTLOSS fill:#ffeeee
    style OPTIMIZER fill:#eeffee
```

The `DocciDataset` class wraps the Google DOCCI dataset and formats it for training:

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `DocciDataset` | Dataset wrapper for image description training | [moondream/finetune/finetune_text.py:54-71]() |
| `text_loss` | Cross-entropy loss function for language modeling | [moondream/finetune/finetune_text.py:34-51]() |
| `text_encoder` | Embedding generation for tokenized text | [moondream/finetune/finetune_text.py:112-125]() |

Sources: [moondream/finetune/finetune_text.py:54-71](), [moondream/finetune/finetune_text.py:108-135](), [moondream/finetune/finetune_text.py:34-51]()

### Hyperparameters and Configuration

The text finetuning uses specific hyperparameter settings optimized for image description tasks:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `LR` | `3e-6` | Base learning rate |
| `EPOCHS` | `3` | Training epochs |
| `GRAD_ACCUM_STEPS` | `128` | Gradient accumulation steps |
| `ANSWER_EOS` | `"<|endoftext|>"` | End-of-sequence token |

Sources: [moondream/finetune/finetune_text.py:18-23]()

## Region Encoder Finetuning

Region encoder finetuning specializes the model for object detection tasks by training the region encoder component. This process uses the `WasteDetection` dataset and implements coordinate and size encoding for bounding box prediction.

### Region Finetuning Pipeline

```mermaid
graph TD
    subgraph "Dataset Processing"
        WASTEDATA["WasteDetection<br/>(moondream/waste_detection)"]
        BOXLABELS["boxes, labels<br/>(Bounding Box Data)"]
        CLASSGROUP["boxes_by_class<br/>(Group by Class)"]
    end
    
    subgraph "Coordinate Encoding"
        ENCCOORD["encode_coordinate<br/>(model.region)"]
        ENCSIZE["encode_size<br/>(model.region)"]
        COORDLABELS["coord_labels<br/>(Binned Coordinates)"]
        SIZELABELS["s_log2_bins<br/>(Log-scale Size Bins)"]
    end
    
    subgraph "Embedding Assembly"
        INSTRUCTION["Detect: class_name<br/>(Instruction Format)"]
        CSEMB["cs_emb<br/>(Coordinate/Size Embeddings)"]
        INPUTSEMB["inputs_embeds<br/>(BOS + IMG + INSTR + CS + EOS)"]
    end
    
    subgraph "Loss Computation"
        HIDDEN["_produce_hidden<br/>(Hidden States)"]
        DECCOORD["decode_coordinate<br/>(Coordinate Logits)"]
        DECSIZE["decode_size<br/>(Size Logits)"]
        REGIONLOSS["region_loss<br/>(c_loss + s_loss)"]
    end
    
    WASTEDATA --> BOXLABELS
    BOXLABELS --> CLASSGROUP
    
    CLASSGROUP --> ENCCOORD
    CLASSGROUP --> ENCSIZE
    ENCCOORD --> COORDLABELS
    ENCSIZE --> SIZELABELS
    
    CLASSGROUP --> INSTRUCTION
    ENCCOORD --> CSEMB
    ENCSIZE --> CSEMB
    INSTRUCTION --> INPUTSEMB
    CSEMB --> INPUTSEMB
    
    INPUTSEMB --> HIDDEN
    HIDDEN --> DECCOORD
    HIDDEN --> DECSIZE
    DECCOORD --> REGIONLOSS
    DECSIZE --> REGIONLOSS
    
    style REGIONLOSS fill:#ffeeee
    style ENCCOORD fill:#eeffee
    style ENCSIZE fill:#eeffee
```

The `WasteDetection` dataset provides specialized object detection training data:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `WasteDetection.__getitem__` | Loads image and bounding box data | [moondream/finetune/finetune_region.py:77-102]() |
| `encode_coordinate` | Converts coordinates to embedding space | [moondream/finetune/finetune_region.py:179-180]() |
| `encode_size` | Converts size values to embedding space | [moondream/finetune/finetune_region.py:181-182]() |
| `region_loss` | Combined coordinate and size loss | [moondream/finetune/finetune_region.py:38-64]() |

Sources: [moondream/finetune/finetune_region.py:67-102](), [moondream/finetune/finetune_region.py:157-229](), [moondream/finetune/finetune_region.py:38-64]()

### Coordinate and Size Encoding

The region encoder uses a binning strategy for coordinate and size prediction:

```mermaid
graph LR
    subgraph "Coordinate Processing"
        RAWCOORD["Raw Coordinates<br/>(bb[0], bb[1])"]
        COORDBIN["Coordinate Bins<br/>(0-1023)"]
        COORDLOSS["Coordinate Loss<br/>(CrossEntropyLoss)"]
    end
    
    subgraph "Size Processing"
        RAWSIZE["Raw Size<br/>(bb[2:4])"]
        LOG2["Log2 Transform<br/>(math.log2)"]
        SIZEBIN["Size Bins<br/>(0-1023)"]
        SIZELOSS["Size Loss<br/>(CrossEntropyLoss)"]
    end
    
    RAWCOORD --> COORDBIN
    COORDBIN --> COORDLOSS
    
    RAWSIZE --> LOG2
    LOG2 --> SIZEBIN
    SIZEBIN --> SIZELOSS
    
    style COORDBIN fill:#ffeeee
    style SIZEBIN fill:#eeffee
```

Sources: [moondream/finetune/finetune_region.py:188-204]()

## Model Saving and Evaluation

Both finetuning pipelines conclude with model serialization using SafeTensors format and support for evaluation workflows.

| Operation | Implementation | File Location |
|-----------|----------------|---------------|
| Model State Saving | `save_file(model.state_dict(), path)` | [moondream/finetune/finetune_text.py:152-155]() |
| Region Model Saving | `save_file(model.state_dict(), path)` | [moondream/finetune/finetune_region.py:253-256]() |
| Waste Detection Eval | `WasteDetection` evaluation class | [moondream/eval/waste_detection.py:54-79]() |

The evaluation infrastructure supports metrics calculation for object detection tasks including precision, recall, and F1 scores using IoU-based matching.

Sources: [moondream/finetune/finetune_text.py:152-155](), [moondream/finetune/finetune_region.py:253-256](), [moondream/eval/waste_detection.py:81-111]()

---

