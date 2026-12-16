<!-- source: DeepWiki mcp.deepwiki.com · repo Vision-CAIR/MiniGPT-4 · page 4 Dataset Management · fetched 2026-11-19 -->

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/README_MINIGPTv2_FINETUNE.md](dataset/README_MINIGPTv2_FINETUNE.md)
- [minigpt4/configs/datasets/coco_bbox/invrefcocop.yaml](minigpt4/configs/datasets/coco_bbox/invrefcocop.yaml)
- [minigpt4/configs/datasets/coco_bbox/refcoco.yaml](minigpt4/configs/datasets/coco_bbox/refcoco.yaml)
- [minigpt4/configs/datasets/coco_bbox/refcocog.yaml](minigpt4/configs/datasets/coco_bbox/refcocog.yaml)
- [minigpt4/configs/datasets/coco_bbox/refcocop.yaml](minigpt4/configs/datasets/coco_bbox/refcocop.yaml)
- [minigpt4/configs/datasets/flickr/caption_to_phrase.yaml](minigpt4/configs/datasets/flickr/caption_to_phrase.yaml)
- [minigpt4/configs/datasets/flickr/default.yaml](minigpt4/configs/datasets/flickr/default.yaml)
- [minigpt4/configs/datasets/multitask_conversation/default.yaml](minigpt4/configs/datasets/multitask_conversation/default.yaml)
- [minigpt4/configs/datasets/nlp/unnatural_instruction.yaml](minigpt4/configs/datasets/nlp/unnatural_instruction.yaml)
- [minigpt4/configs/datasets/ocrvqa/ocrvqa.yaml](minigpt4/configs/datasets/ocrvqa/ocrvqa.yaml)
- [minigpt4/configs/datasets/okvqa/defaults.yaml](minigpt4/configs/datasets/okvqa/defaults.yaml)
- [minigpt4/configs/datasets/textcaps/caption.yaml](minigpt4/configs/datasets/textcaps/caption.yaml)
- [minigpt4/configs/datasets/vg/ref.yaml](minigpt4/configs/datasets/vg/ref.yaml)

</details>



The Dataset Management system in MiniGPT-4 handles the configuration, loading, preprocessing, and integration of diverse datasets used for training and evaluating MiniGPT-4 and MiniGPT-v2 models. This document explains how datasets are structured, configured, and utilized within the project framework.

For information about how datasets are used in training, see [Training Pipeline](#3).

## Dataset Management Architecture

The dataset management system follows a modular architecture that enables flexible configuration and seamless integration of various datasets.

```mermaid
flowchart TD
    subgraph ConfigFiles["Configuration Files"]
        YAML["YAML Config Files
        minigpt4/configs/datasets/*.yaml"]
        EnvVar["Environment Variable
        ${MINIGPTv2_DATASET}"]
    end
    
    subgraph BuilderClasses["Builder Classes"]
        BaseBuilder["BaseDatasetBuilder"]
        RefCOCOBuilder["RefCOCOBuilder"]
        VQABuilder["VQABuilder"]
        CaptionBuilder["CaptionBuilder"]
        LlavaBuilder["LlavaBuilder"]
    end
    
    subgraph RegistrySystem["Registry System"]
        registry_utils["registry_utils.py"]
        DatasetRegistry["DATASET_REGISTRY"]
    end
    
    subgraph Processors["Processor Classes"]
        VisProcessor["vis_processor"]
        TextProcessor["text_processor"]
    end
    
    YAML --> DatasetRegistry
    EnvVar --> YAML
    DatasetRegistry --> BaseBuilder
    BaseBuilder --> RefCOCOBuilder
    BaseBuilder --> VQABuilder
    BaseBuilder --> CaptionBuilder
    BaseBuilder --> LlavaBuilder
    
    RefCOCOBuilder --> VisProcessor
    RefCOCOBuilder --> TextProcessor
    VQABuilder --> VisProcessor
    VQABuilder --> TextProcessor
    CaptionBuilder --> VisProcessor
    CaptionBuilder --> TextProcessor
    LlavaBuilder --> VisProcessor
    LlavaBuilder --> TextProcessor
    
    VisProcessor --> ModelInput["Model Input Data"]
    TextProcessor --> ModelInput
```

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md`
- Various dataset configuration files in `minigpt4/configs/datasets/`

## Dataset Configuration System

Datasets are configured using YAML files located in the `minigpt4/configs/datasets/` directory. These files specify:

1. Dataset name and type
2. Paths to image directories and annotation files
3. Dataset-specific parameters

The environment variable `${MINIGPTv2_DATASET}` serves as the base directory for dataset storage.

Example configuration for a referring expression dataset:

```yaml
datasets:
  refcoco:
    data_type: images
    build_info:
      image_path: /path/to/coco/images
      ann_path: /path/to/refcoco_annotations
      dataset: refcoco
      splitBy: unc
```

Sources:
- `minigpt4/configs/datasets/coco_bbox/refcoco.yaml`
- `dataset/README_MINIGPTv2_FINETUNE.md`

## Supported Datasets

MiniGPT-4 supports a wide variety of datasets categorized by their purpose and structure:

| Category | Datasets | Purpose | Configuration Files |
|----------|----------|---------|---------------------|
| Image-Text | COCO Captions, Visual Genome | General vision-language understanding | `minigpt4/configs/datasets/coco/caption.yaml`, `minigpt4/configs/datasets/vg/ref.yaml` |
| Visual Question Answering | COCO VQA, OKVQA, AOK-VQA, OCR-VQA, GQA | Teaching the model to answer questions about images | `minigpt4/configs/datasets/coco/defaults_vqa.yaml`, `minigpt4/configs/datasets/okvqa/defaults.yaml`, etc. |
| Referring Expression | RefCOCO, RefCOCO+, RefCOCOg | Training visual grounding capabilities | `minigpt4/configs/datasets/coco_bbox/refcoco.yaml`, etc. |
| Conversation | Multi-task conversation, LLaVA | Training dialog capabilities | `minigpt4/configs/datasets/multitask_conversation/default.yaml`, `minigpt4/configs/datasets/llava/*.yaml` |
| Text-Only | Filtered unnatural instruction | Improving language capabilities | `minigpt4/configs/datasets/nlp/unnatural_instruction.yaml` |
| Specialized | TextCaps, Filtered Flickr-30k | Task-specific capabilities | `minigpt4/configs/datasets/textcaps/caption.yaml`, `minigpt4/configs/datasets/flickr/*.yaml` |

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md`

## Dataset Organization and Setup

The following diagram illustrates how datasets are organized and their role in different training stages:

```mermaid
flowchart TD
    subgraph DatasetTypes["Dataset Types"]
        ImageText["Image-Text Datasets"]
        VQA["VQA Datasets"]
        RefExp["Referring Expression"]
        Conversation["Conversation Datasets"]
        NLP["Text-only Datasets"]
    end
    
    subgraph TrainingStages["Training Stages"]
        Pretrain["Pretraining (Stage 1)"]
        Finetune["Finetuning (Stage 2)"]
    end
    
    subgraph Evaluation["Evaluation Tasks"]
        VQAEval["VQA Evaluation"]
        RefEval["Referring Expression Evaluation"]
        GenEval["Generation Quality"]
    end
    
    ImageText --> Pretrain
    ImageText --> Finetune
    VQA --> Finetune
    VQA --> VQAEval
    RefExp --> Finetune
    RefExp --> RefEval
    Conversation --> Finetune
    Conversation --> GenEval
    NLP --> Finetune
    
    Pretrain --> Finetune
```

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md`

### Setting Up Datasets

To properly set up datasets for MiniGPT-4/v2:

1. Set the environment variable `${MINIGPTv2_DATASET}` to your base dataset directory
2. Download the required datasets from their respective sources
3. Organize files according to the expected directory structure
4. Update configuration files with correct paths

For example, to set up COCO Captions:

```
${MINIGPTv2_DATASET}
├── coco
│   ├── images
├── coco_captions
│   └── annotations
│       ├── coco_karpathy_train.json
```

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:26-47`

## Integration with Training Pipeline

Dataset management integrates with the training pipeline through a well-defined workflow:

```mermaid
flowchart TD
    subgraph ConfigSystem["Configuration System"]
        train_config["train_config.yaml"]
        dataset_config["dataset_config.yaml"]
    end
    
    subgraph RunnerSystem["Training Pipeline"]
        train_script["train.py"]
        RunnerClass["RunnerBase"]
        TaskClass["BaseTask"]
    end
    
    subgraph DatasetSystem["Dataset System"]
        DATASET_REGISTRY["DATASET_REGISTRY.get_builder()"]
        DatasetBuilder["dataset_builder.build_dataset()"]
        DataLoader["torch.utils.data.DataLoader"]
    end
    
    subgraph ModelSystem["Model System"]
        ModelClass["MiniGPTBase"]
        ModuleRegistry["MODULE_REGISTRY"]
    end
    
    train_config --> train_script
    dataset_config --> DATASET_REGISTRY
    train_script --> RunnerClass
    RunnerClass --> TaskClass
    
    train_script --> DATASET_REGISTRY
    DATASET_REGISTRY --> DatasetBuilder
    DatasetBuilder --> DataLoader
    
    train_script --> ModuleRegistry
    ModuleRegistry --> ModelClass
    
    DataLoader --> TaskClass
    ModelClass --> TaskClass
```

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md`

## Dataset Details by Category

### Image-Text Datasets

#### COCO Captions
Used for training the model to generate descriptive captions for images.

**Configuration File:** `minigpt4/configs/datasets/coco/caption.yaml`
**Directory Structure:**
```
${MINIGPTv2_DATASET}
├── coco
│   ├── images  # COCO 2014 images
├── coco_captions
│   └── annotations
│       ├── coco_karpathy_train.json
```

#### Visual Genome
Contains region descriptions and visual relationships.

**Configuration File:** `minigpt4/configs/datasets/vg/ref.yaml`
**Directory Structure:**
```
${MINIGPTv2_DATASET}
├── visual_genome
│   ├── VG_100K
│   ├── VG_100K_2
│   └── region_descriptions.json
│   └── image_data.json
```

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:26-47`
- `dataset/README_MINIGPTv2_FINETUNE.md:69-84`

### Visual Question Answering Datasets

The project uses several VQA datasets, including:

- **COCO VQA**: Basic visual question answering
- **OKVQA**: Requires outside knowledge beyond the image
- **AOK-VQA**: Advanced version with more complex questions
- **OCR-VQA**: Focuses on text within images
- **GQA**: Requires compositional reasoning over scene graphs

Each dataset has its own configuration file in the `minigpt4/configs/datasets/` directory.

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:53-65`
- `dataset/README_MINIGPTv2_FINETUNE.md:138-210`
- `minigpt4/configs/datasets/okvqa/defaults.yaml`
- `minigpt4/configs/datasets/ocrvqa/ocrvqa.yaml`

### Referring Expression Datasets

Three main datasets train the model to identify objects based on natural language expressions:

- **RefCOCO**: Standard referring expressions
- **RefCOCO+**: Expressions avoiding location descriptions
- **RefCOCOg**: Longer, more complex expressions

**Configurations:**
- `minigpt4/configs/datasets/coco_bbox/refcoco.yaml`
- `minigpt4/configs/datasets/coco_bbox/refcocop.yaml`
- `minigpt4/configs/datasets/coco_bbox/refcocog.yaml`

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:103-132`
- `minigpt4/configs/datasets/coco_bbox/refcoco.yaml`
- `minigpt4/configs/datasets/coco_bbox/refcocop.yaml`
- `minigpt4/configs/datasets/coco_bbox/refcocog.yaml`

### Conversation Datasets

#### Multi-task Conversation
Training data for conversational abilities across multiple visual tasks.

**Configuration:** `minigpt4/configs/datasets/multitask_conversation/default.yaml`

#### LLaVA
Comprehensive multimodal conversation dataset split into three components:
- Complex reasoning
- Detailed descriptions
- Conversation

**Configurations:**
- `minigpt4/configs/datasets/llava/conversation.yaml`
- `minigpt4/configs/datasets/llava/detail.yaml`
- `minigpt4/configs/datasets/llava/reason.yaml`

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:236-249`
- `dataset/README_MINIGPTv2_FINETUNE.md:268-285`
- `minigpt4/configs/datasets/multitask_conversation/default.yaml`

### Text-Only Datasets

#### Filtered Unnatural Instruction
Text-only dataset with very long sentences removed from the original Unnatural Instruction dataset.

**Configuration:** `minigpt4/configs/datasets/nlp/unnatural_instruction.yaml`

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:253-265`
- `minigpt4/configs/datasets/nlp/unnatural_instruction.yaml`

### Specialized Datasets

#### TextCaps
Focuses on generating captions that include text found in images.

**Configuration:** `minigpt4/configs/datasets/textcaps/caption.yaml`

#### Filtered Flickr-30k
Contains grounded image captions with bounding box annotations.

**Configurations:**
- `minigpt4/configs/datasets/flickr/default.yaml`
- `minigpt4/configs/datasets/flickr/caption_to_phrase.yaml`
- `minigpt4/configs/datasets/flickr/object_to_phrase.yaml`

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md:88-100`
- `dataset/README_MINIGPTv2_FINETUNE.md:215-233`
- `minigpt4/configs/datasets/textcaps/caption.yaml`
- `minigpt4/configs/datasets/flickr/default.yaml`
- `minigpt4/configs/datasets/flickr/caption_to_phrase.yaml`

## Dataset Processing Flow

The dataset processing flow follows these general steps:

1. YAML configuration files define dataset parameters
2. The Dataset Registry identifies and instantiates the appropriate builder
3. Dataset builders load and process raw data
4. Vision and text processors transform inputs into model-compatible format
5. DataLoaders provide batched data to the training/evaluation pipeline

This modular approach allows for easy addition of new datasets and processing methods.

Sources:
- `dataset/README_MINIGPTv2_FINETUNE.md`

## Conclusion

The Dataset Management system in MiniGPT-4 provides a flexible framework for incorporating diverse datasets into training and evaluation pipelines. By properly configuring paths and parameters in the YAML files, users can leverage a wide range of vision-language datasets to train and evaluate MiniGPT-4 and MiniGPT-v2 models.

For information on how these datasets are used in training, see [Training Pipeline](#3), [Pretraining (Stage 1)](#3.1), and [Fine-tuning (Stage 2)](#3.2).

---

