<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page MultimodalEditor · fetched 2026-11-19 -->

# MultimodalEditor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyeditor/dataset/ComprehendEdit.py](easyeditor/dataset/ComprehendEdit.py)
- [easyeditor/dataset/__init__.py](easyeditor/dataset/__init__.py)
- [easyeditor/dataset/coco_caption.py](easyeditor/dataset/coco_caption.py)
- [easyeditor/dataset/personality.py](easyeditor/dataset/personality.py)
- [easyeditor/dataset/vqa.py](easyeditor/dataset/vqa.py)
- [easyeditor/editors/__init__.py](easyeditor/editors/__init__.py)
- [easyeditor/editors/concept_editor.py](easyeditor/editors/concept_editor.py)
- [easyeditor/editors/multimodal_editor.py](easyeditor/editors/multimodal_editor.py)
- [easyeditor/editors/per_editor.py](easyeditor/editors/per_editor.py)
- [easyeditor/models/ike/__init__.py](easyeditor/models/ike/__init__.py)
- [easyeditor/models/ike/ike_main.py](easyeditor/models/ike/ike_main.py)
- [easyeditor/models/mend/__init__.py](easyeditor/models/mend/__init__.py)
- [easyeditor/trainer/MultimodalTrainer.py](easyeditor/trainer/MultimodalTrainer.py)
- [easyeditor/trainer/PerTrainer.py](easyeditor/trainer/PerTrainer.py)
- [easyeditor/trainer/__init__.py](easyeditor/trainer/__init__.py)
- [examples/CCKS2025.md](examples/CCKS2025.md)
- [examples/run_convsent_llama2.py](examples/run_convsent_llama2.py)
- [multimodal_edit.py](multimodal_edit.py)

</details>



## Purpose and Scope

The MultimodalEditor is a specialized editor class in the EasyEdit framework designed for editing knowledge in vision-language models. It enables precise modifications to how multimodal models process and respond to images and associated text prompts. This includes tasks like Visual Question Answering (VQA) and image captioning.

For text-only editing, see [BaseEditor](#2.1.1). For safety-focused editing, see [SafetyEditor](#2.1.3).

## Overview

The MultimodalEditor extends EasyEdit's knowledge editing capabilities to vision-language models, enabling targeted modifications to how these models interpret and respond to images. It supports multiple editing methods and various multimodal model architectures.

```mermaid
graph TD
    subgraph "MultimodalEditor System"
        ME["MultimodalEditor Class"]
        
        subgraph "Supported Models"
            MM1["BLIP2"]
            MM2["MiniGPT4"]
            MM3["LLaVA-OneVision"]
            MM4["Qwen2-VL"]
        end
        
        subgraph "Editing Methods"
            EM1["MEND"]
            EM2["SERAC"]
            EM3["IKE"]
            EM4["WISE"]
            EM5["LoRA"]
            EM6["GRACE"]
        end
        
        subgraph "Core Functions"
            CF1["edit()"]
            CF2["edit_dataset()"]
            CF3["_prepare_requests()"]
        end
        
        subgraph "Evaluation Metrics"
            EV1["Rewrite Accuracy"]
            EV2["Rephrase Accuracy"]
            EV3["Rephrase Image Accuracy"]
            EV4["Locality Accuracy"]
            EV5["Multimodal Locality Accuracy"]
        end
        
        ME --> MM1
        ME --> MM2
        ME --> MM3
        ME --> MM4
        
        ME --> EM1
        ME --> EM2
        ME --> EM3
        ME --> EM4
        ME --> EM5
        ME --> EM6
        
        ME --> CF1
        ME --> CF2
        ME --> CF3
        
        CF1 --> EV1
        CF1 --> EV2
        CF1 --> EV3
        CF1 --> EV4
        CF1 --> EV5
    end
```

Sources: [easyeditor/editors/multimodal_editor.py:48-157](), [multimodal_edit.py:4-50]()

## Class Structure

The MultimodalEditor is implemented as a class with the following structure:

```mermaid
classDiagram
    class MultimodalEditor {
        +model_name: str
        +apply_algo: function
        +alg_name: str
        +model: Object
        +tok: Tokenizer
        +vis_tok: ImageProcessor
        +from_hparams(hparams: HyperParams): MultimodalEditor
        +edit(prompts, targets, image, file_type, rephrase_prompts, rephrase_image, locality_inputs): Tuple
        +edit_dataset(ds: Dataset): Tuple
        -_prepare_requests(prompts, targets, image, rephrase_prompts, rephrase_image, locality_inputs): List
        -_chunks(arr, n): Generator
        -_init_ds(ds: Dataset): Dict
    }
```

Sources: [easyeditor/editors/multimodal_editor.py:48-547]()

## Initialization

The MultimodalEditor is initialized with hyperparameters that specify the model type, editing algorithm, and other configuration options. It supports several multimodal models out of the box.

```python
editor = MultimodalEditor.from_hparams(hparams)
```

The initialization process loads the specified multimodal model and its associated tokenizers/processors:

### Supported Models

1. **BLIP2**: Vision-language model with OPT as the language model
2. **MiniGPT4**: Vision-language model integrating LLaMA
3. **LLaVA-OneVision**: A variant of LLaVA for vision-language tasks
4. **Qwen2-VL**: Qwen2's vision-language model

Sources: [easyeditor/editors/multimodal_editor.py:52-162]()

## Editing Workflow

The editing process follows a structured workflow:

```mermaid
flowchart TD
    A["Initialize MultimodalEditor"] --> B["Prepare Edit Requests"]
    B --> C["Apply Editing Algorithm"]
    C --> D["Evaluate Edited Model"]
    D --> E["Return Metrics & Edited Model"]
    
    subgraph "Request Preparation"
        B1["Process Prompts"]
        B2["Process Images"]
        B3["Process Targets"]
        B4["Setup Locality Tests"]
    end
    
    subgraph "Evaluation Metrics"
        D1["Rewrite Accuracy"]
        D2["Rephrase Accuracy"]
        D3["Rephrase Image Accuracy"]
        D4["Locality Accuracy"]
        D5["Multimodal Locality Accuracy"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> D5
```

Sources: [easyeditor/editors/multimodal_editor.py:164-405](), [multimodal_edit.py:297-439]()

## Key Methods

### edit()

The `edit()` method is the primary interface for modifying a single instance or batch of knowledge in multimodal models.

**Parameters:**
- `prompts`: Text prompts to edit (questions about images)
- `targets`: Target responses for the prompts
- `image`: Image file paths or preprocessed image tensors
- `file_type`: Type of file (image, video, text)
- `rephrase_prompts`: Optional rephrased versions of prompts (for generalization testing)
- `rephrase_image`: Optional alternative images (for cross-image generalization testing)
- `locality_inputs`: Inputs for testing knowledge locality

**Returns:**
- `all_metrics`: Evaluation metrics for the edit
- `edited_model`: The modified model
- `weights_copy`: Original weights (for restoring)

Sources: [easyeditor/editors/multimodal_editor.py:164-405]()

### edit_dataset()

The `edit_dataset()` method enables batch editing of entire datasets of multimodal examples.

**Parameters:**
- `ds`: Dataset containing edit examples
- `keep_original_weight`: Whether to keep a copy of original weights
- `verbose`: Whether to print detailed logs

**Returns:**
- `all_metrics`: Evaluation metrics for all edits
- `edited_model`: The modified model
- `weights_copy`: Original weights (for restoring)

Sources: [easyeditor/editors/multimodal_editor.py:407-516]()

## Data Processing

The MultimodalEditor includes specialized methods for processing multimodal inputs:

### _prepare_requests()

This method converts raw inputs into a structured format for editing:

- Processes image inputs using appropriate processors (BlipImageEvalProcessor, LLaVAOneVisionProcessor, or Qwen2VLProcessor)
- Formats text prompts and targets
- Prepares locality test inputs for both text and vision

Sources: [easyeditor/editors/multimodal_editor.py:548-647]()

## Supported Editing Methods

The MultimodalEditor supports various editing algorithms for multimodal models:

1. **MEND (Meta-Learning for Editing)**: Meta-learning approach for editing models
2. **SERAC (Search Relevant And Compress)**: Memory-based editing that searches for relevant contexts
3. **IKE (In-Context Knowledge Editing)**: Uses in-context learning to edit knowledge
4. **WISE (Word-Informed SEarch)**: Memory-based editing with word-informed search
5. **LoRA (Low-Rank Adaptation)**: Parameter-efficient fine-tuning method
6. **GRACE (GRAdient-based knowledge Correction)**: Gradient-based memory method

Sources: [easyeditor/editors/multimodal_editor.py:62-64](), [multimodal_edit.py:5-8]()

## Evaluation Metrics

The MultimodalEditor evaluates edits using several metrics:

1. **Rewrite Accuracy**: How well the model responds to the exact edited prompt-image pair
2. **Rephrase Accuracy**: How well the edit generalizes to rephrased prompts with the same image
3. **Rephrase Image Accuracy**: How well the edit generalizes to alternative images with the same prompt
4. **Locality Accuracy**: How well the model preserves unrelated text knowledge
5. **Multimodal Locality Accuracy**: How well the model preserves unrelated visual-text knowledge

```mermaid
graph LR
    subgraph "Evaluation Dimensions"
        R["Reliability"]
        G["Generalization"]
        L["Locality"]
    end
    
    subgraph "Metrics"
        M1["Rewrite Accuracy"]
        M2["Rephrase Accuracy"]
        M3["Rephrase Image Accuracy"]
        M4["Locality Accuracy"]
        M5["Multimodal Locality Accuracy"]
    end
    
    R --> M1
    G --> M2
    G --> M3
    L --> M4
    L --> M5
```

Sources: [easyeditor/editors/multimodal_editor.py:376-393](), [multimodal_edit.py:13-23](), [easyeditor/evaluate/multimodal_evaluate.py:28-136]()

## Example Usage

Below is a simplified example of using the MultimodalEditor to edit a VQA model:

```python
# Initialize hyperparameters
hparams = MENDMultimodalHparams.from_hparams('hparams/MEND/blip2.yaml')

# Create editor
editor = MultimodalEditor.from_hparams(hparams)

# Define edit inputs
prompts = ["How many tennis balls are in the picture?"]
targets = ["2"]
images = ["val2014/COCO_val2014_000000451435.jpg"]
file_types = ["image"]
rephrase_prompts = ["What is the number of tennis balls depicted in the image?"]
rephrase_images = ["val2014_image_rephrase/451435003_COCO_val2014_000000451435.png"]
locality_inputs = {
    'text': {
        'prompt': ["what purpose did seasonal monsoon winds have on trade"],
        'ground_truth': ["enabled European empire expansion into the Americas"]
    },
    'vision': {
        'prompt': ["What sport can you use this for?"],
        'ground_truth': ["riding"],
        'image': ["val2014/COCO_val2014_000000297147.jpg"]
    }
}

# Perform the edit
metrics, edited_model, _ = editor.edit(
    prompts=prompts,
    targets=targets,
    image=images,
    file_type=file_types,
    rephrase_prompts=rephrase_prompts,
    rephrase_image=rephrase_images,
    locality_inputs=locality_inputs
)

# Print results
print(f"Rewrite accuracy: {metrics[0]['post']['rewrite_acc']}")
print(f"Rephrase accuracy: {metrics[0]['post']['rephrase_acc']}")
print(f"Locality accuracy: {metrics[0]['post']['locality_acc']}")
```

Sources: [multimodal_edit.py:297-439]()

## Editing Tasks and Models

The MultimodalEditor supports two main types of multimodal editing tasks:

### Visual Question Answering (VQA)

Edits how models answer specific questions about images. For example:
- Changing the answer to "How many tennis balls are in the picture?" from "3" to "2"
- Modifying the identified object name in "What is the red food?" from "apples" to "tomatoes"

### Image Captioning

Edits how models generate captions for images. For example:
- Changing the caption from "A kitchen with wooden utensils" to "A selection of wooden kitchen tools on a counter"
- Editing the description of a scene from "Bikers on a road" to "Bicyclists on a city street, most not using the bike lane"

The following table shows the supported models for each task:

| Model | VQA Support | Captioning Support |
|-------|-------------|-------------------|
| BLIP2 | ✓ | ✓ |
| MiniGPT4 | ✓ | ✓ |
| LLaVA-OneVision | ✓ | ✓ |
| Qwen2-VL | ✓ | ✓ |

Sources: [multimodal_edit.py:297-390](), [easyeditor/editors/multimodal_editor.py:70-157]()

## Dataset Integration

The MultimodalEditor supports editing models using datasets specifically designed for multimodal editing:

1. **CaptionDataset**: For image captioning edits
2. **VQADataset**: For visual question answering edits

These datasets provide structured access to image-text pairs with edit specifications.

```mermaid
graph TD
    ME["MultimodalEditor"]
    DS1["CaptionDataset"]
    DS2["VQADataset"]
    
    subgraph "Dataset Structure"
        I["Image Data"]
        P["Prompts"]
        T["Targets"]
        R["Rephrases"]
        RI["Rephrase Images"]
        L["Locality Tests"]
    end
    
    ME --> DS1
    ME --> DS2
    
    DS1 --> I
    DS1 --> P
    DS1 --> T
    DS1 --> R
    DS1 --> RI
    DS1 --> L
    
    DS2 --> I
    DS2 --> P
    DS2 --> T
    DS2 --> R
    DS2 --> RI
    DS2 --> L
```

Sources: [multimodal_edit.py:25-75](), [easyeditor/editors/multimodal_editor.py:411-417]()

## Implementation Details

### Model Loading and Processing

The MultimodalEditor handles different model architectures with specialized loading processes:

- **BLIP2**: Loads Blip2OPT model with EVA-CLIP for vision and OPT for language
- **MiniGPT4**: Loads MiniGPT4 model with EVA-CLIP for vision and LLaMA for language
- **LLaVA-OneVision**: Uses LlavaOnevisionForConditionalGeneration with its processor
- **Qwen2-VL**: Uses Qwen2VLForConditionalGeneration with its processor

Each model has its own image processor to convert raw images into the format expected by the model's vision encoder.

Sources: [easyeditor/editors/multimodal_editor.py:70-157]()

### Sequential vs. Single Editing

The MultimodalEditor supports two editing modes:

1. **Sequential Editing**: Applies multiple edits in sequence, with each edit building on the previous one
2. **Single Editing**: Applies each edit independently to the original model

The mode is controlled via the `sequential_edit` parameter in the `edit()` method.

Sources: [easyeditor/editors/multimodal_editor.py:200-296]()

## Integration with EasyEdit Framework

The MultimodalEditor integrates with the broader EasyEdit framework:

```mermaid
graph TD
    EF["EasyEdit Framework"]
    BE["BaseEditor"]
    ME["MultimodalEditor"]
    SE["SafetyEditor"]
    CE["ConceptEditor"]
    PE["PerEditor"]
    
    EF --> BE
    EF --> ME
    EF --> SE
    EF --> CE
    EF --> PE
    
    subgraph "MultimodalEditor Components"
        EM["Editing Methods"]
        MP["Model Processors"]
        DL["Dataset Loaders"]
        EM1["Evaluation Metrics"]
    end
    
    ME --> EM
    ME --> MP
    ME --> DL
    ME --> EM1
```

Sources: [easyeditor/editors/multimodal_editor.py:4-47]()

---

