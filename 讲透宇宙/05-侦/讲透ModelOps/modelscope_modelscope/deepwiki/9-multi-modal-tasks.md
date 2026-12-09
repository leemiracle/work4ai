<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/modelscope · page 9 Multi-Modal Tasks · fetched 2026-11-28 -->

# Multi-Modal Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/metrics/accuracy_metric.py](modelscope/metrics/accuracy_metric.py)
- [modelscope/metrics/ned_metric.py](modelscope/metrics/ned_metric.py)
- [modelscope/metrics/text_generation_metric.py](modelscope/metrics/text_generation_metric.py)
- [modelscope/models/multi_modal/__init__.py](modelscope/models/multi_modal/__init__.py)
- [modelscope/models/multi_modal/mplug/__init__.py](modelscope/models/multi_modal/mplug/__init__.py)
- [modelscope/models/multi_modal/mplug/configuration_mplug.py](modelscope/models/multi_modal/mplug/configuration_mplug.py)
- [modelscope/models/multi_modal/mplug/modeling_mplug.py](modelscope/models/multi_modal/mplug/modeling_mplug.py)
- [modelscope/models/multi_modal/mplug/mvit.py](modelscope/models/multi_modal/mplug/mvit.py)
- [modelscope/models/multi_modal/mplug_for_all_tasks.py](modelscope/models/multi_modal/mplug_for_all_tasks.py)
- [modelscope/models/multi_modal/ofa/utils/constant.py](modelscope/models/multi_modal/ofa/utils/constant.py)
- [modelscope/models/multi_modal/ofa_for_all_tasks.py](modelscope/models/multi_modal/ofa_for_all_tasks.py)
- [modelscope/pipelines/multi_modal/__init__.py](modelscope/pipelines/multi_modal/__init__.py)
- [modelscope/pipelines/multi_modal/image_captioning_pipeline.py](modelscope/pipelines/multi_modal/image_captioning_pipeline.py)
- [modelscope/pipelines/multi_modal/ocr_recognition_pipeline.py](modelscope/pipelines/multi_modal/ocr_recognition_pipeline.py)
- [modelscope/pipelines/multi_modal/visual_entailment_pipeline.py](modelscope/pipelines/multi_modal/visual_entailment_pipeline.py)
- [modelscope/pipelines/multi_modal/visual_grounding_pipeline.py](modelscope/pipelines/multi_modal/visual_grounding_pipeline.py)
- [modelscope/pipelines/multi_modal/visual_question_answering_pipeline.py](modelscope/pipelines/multi_modal/visual_question_answering_pipeline.py)
- [modelscope/pipelines/nlp/summarization_pipeline.py](modelscope/pipelines/nlp/summarization_pipeline.py)
- [modelscope/pipelines/nlp/text_classification_pipeline.py](modelscope/pipelines/nlp/text_classification_pipeline.py)
- [modelscope/preprocessors/multi_modal.py](modelscope/preprocessors/multi_modal.py)
- [modelscope/preprocessors/ofa/__init__.py](modelscope/preprocessors/ofa/__init__.py)
- [modelscope/preprocessors/ofa/asr.py](modelscope/preprocessors/ofa/asr.py)
- [modelscope/preprocessors/ofa/base.py](modelscope/preprocessors/ofa/base.py)
- [modelscope/preprocessors/ofa/image_captioning.py](modelscope/preprocessors/ofa/image_captioning.py)
- [modelscope/preprocessors/ofa/image_classification.py](modelscope/preprocessors/ofa/image_classification.py)
- [modelscope/preprocessors/ofa/ocr_recognition.py](modelscope/preprocessors/ofa/ocr_recognition.py)
- [modelscope/preprocessors/ofa/summarization.py](modelscope/preprocessors/ofa/summarization.py)
- [modelscope/preprocessors/ofa/text_classification.py](modelscope/preprocessors/ofa/text_classification.py)
- [modelscope/preprocessors/ofa/utils/collate.py](modelscope/preprocessors/ofa/utils/collate.py)
- [modelscope/preprocessors/ofa/visual_entailment.py](modelscope/preprocessors/ofa/visual_entailment.py)
- [modelscope/preprocessors/ofa/visual_grounding.py](modelscope/preprocessors/ofa/visual_grounding.py)
- [modelscope/preprocessors/ofa/visual_question_answering.py](modelscope/preprocessors/ofa/visual_question_answering.py)
- [modelscope/trainers/multi_modal/__init__.py](modelscope/trainers/multi_modal/__init__.py)
- [modelscope/trainers/multi_modal/mplug/__init__.py](modelscope/trainers/multi_modal/mplug/__init__.py)
- [modelscope/trainers/multi_modal/mplug/mplug_trainer.py](modelscope/trainers/multi_modal/mplug/mplug_trainer.py)
- [modelscope/trainers/multi_modal/ofa/ofa_trainer.py](modelscope/trainers/multi_modal/ofa/ofa_trainer.py)
- [modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py](modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py)
- [modelscope/utils/chinese_utils.py](modelscope/utils/chinese_utils.py)
- [requirements/multi-modal.txt](requirements/multi-modal.txt)
- [tests/pipelines/test_ofa_tasks.py](tests/pipelines/test_ofa_tasks.py)
- [tests/trainers/test_finetune_mplug.py](tests/trainers/test_finetune_mplug.py)
- [tests/trainers/test_finetune_text_generation.py](tests/trainers/test_finetune_text_generation.py)
- [tests/trainers/test_ofa_trainer.py](tests/trainers/test_ofa_trainer.py)

</details>



Multi-modal tasks involve processing information across different modalities such as text, images, audio, and video. ModelScope provides comprehensive support for multi-modal applications through specialized models, preprocessors, trainers, and pipelines. This page documents the multi-modal capabilities in the ModelScope framework, focusing on the supported tasks, architectures, and practical usage patterns.

## Overview of Multi-Modal Support

ModelScope supports a variety of multi-modal tasks:

| Task Type | Description | Key Implementations |
|-----------|-------------|---------------------|
| Text-to-Image Generation | Generate images from text descriptions using diffusion models | Stable Diffusion, LoRA, Custom Diffusion, Dreambooth |
| Image Captioning | Generate descriptive text from images | OFA image captioning |
| Visual Question Answering | Answer questions about image content | OFA VQA |
| Visual Grounding | Locate objects in images based on text descriptions | OFA visual grounding |
| Visual Entailment | Determine if a text statement is entailed by an image | OFA visual entailment |
| OCR Recognition | Extract text from images | OFA OCR recognition |
| Multi-modal Embeddings | Generate joint embeddings for text and images | CLIP, VLDoc |
| Video Understanding | Process video data with text | HiTeA |

Sources:
- [modelscope/models/multi_modal/ofa_for_all_tasks.py:31-42](]
- [modelscope/preprocessors/multi_modal.py:34-36](]
- [modelscope/preprocessors/ofa/image_captioning.py](]
- [modelscope/preprocessors/ofa/visual_question_answering.py](]

## Architecture Overview

```mermaid
flowchart TD
    subgraph "Multi-Modal System Architecture"
        Pipeline["Pipeline System"]
        
        subgraph "Multi-Modal Models"
            OFA["OFA (One For All)"]
            Diffusion["Diffusion Models"]
            CLIP["CLIP"]
            MPlug["MPlug"]
            VLDoc["VLDoc"]
            HiTeA["HiTeA"]
        end
        
        subgraph "Multi-Modal Preprocessors"
            OfaPreprocessor["OfaPreprocessor"]
            DiffusionPreprocessor["DiffusionImageGenerationPreprocessor"]
            CLIPPreprocessor["CLIPPreprocessor"]
            MPlugPreprocessor["MPlugPreprocessor"]
            HiTeAPreprocessor["HiTeAPreprocessor"]
            MplugOwlPreprocessor["MplugOwlPreprocessor"]
        end
        
        subgraph "Multi-Modal Trainers"
            OFATrainer["OFATrainer"]
            CustomDiffusionTrainer["CustomDiffusionTrainer"]
            LoraDiffusionTrainer["LoraDiffusionTrainer"]
            DreamboothTrainer["DreamboothDiffusionTrainer"]
        end
        
        Pipeline -->|uses| Multi-Modal Models
        Pipeline -->|uses| Multi-Modal Preprocessors
        OFATrainer -->|trains| OFA
        CustomDiffusionTrainer -->|fine-tunes| Diffusion
        LoraDiffusionTrainer -->|fine-tunes| Diffusion
        DreamboothTrainer -->|fine-tunes| Diffusion
    end

    User[(User)] -->|interacts with| Pipeline
```

Sources:
- [modelscope/preprocessors/multi_modal.py:39-797](]
- [modelscope/trainers/multi_modal/ofa/ofa_trainer.py](]
- [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py](]
- [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py](]
- [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py](]

## OFA Framework

OFA (One For All) is a unified framework in ModelScope that supports multiple vision-language tasks. It uses a single model architecture that can be adapted to different multi-modal tasks through specific preprocessing and inference methods.

```mermaid
flowchart TD
    subgraph "OFA Architecture"
        OfaModel["OFAModel"]
        OfaTokenizer["OFATokenizer/OFATokenizerZH"]
        
        subgraph "Task Types"
            ImageCaptioning["Image Captioning"]
            OcrRecognition["OCR Recognition"]
            VisualGrounding["Visual Grounding"]
            VQA["Visual Question Answering"]
            VisualEntailment["Visual Entailment"]
            ImageClassification["Image Classification"]
            TextClassification["Text Classification"]
            TextSummarization["Text Summarization"]
            ASR["Auto Speech Recognition"]
            Sudoku["Sudoku"]
            Text2SQL["Text2SQL"]
        end
        
        subgraph "Inference Methods"
            TextGenInference["_text_gen_inference()"]
            VisualGroundingInference["_visual_grounding_inference()"]
            TraverseInference["_traverse_inference()"]
        end
        
        OfaPreprocessor["OfaPreprocessor"] -->|task-specific preprocess| TaskPreprocessors
        
        subgraph "TaskPreprocessors"
            ImageCaptioningPreprocessor["OfaImageCaptioningPreprocessor"]
            OcrPreprocessor["OfaOcrRecognitionPreprocessor"]
            VQAPreprocessor["OfaVisualQuestionAnsweringPreprocessor"]
            GroundingPreprocessor["OfaVisualGroundingPreprocessor"]
            EntailmentPreprocessor["OfaVisualEntailmentPreprocessor"]
            OtherPreprocessors["Other Task Preprocessors"]
        end
    end
    
    OfaModel -->|uses| OfaTokenizer
    Task Types -->|routed to| Inference Methods
    OfaModel -->|forward| OfaForAllTasks["OfaForAllTasks"]
    TaskPreprocessors -->|provides input for| OfaForAllTasks
```

Sources:
- [modelscope/models/multi_modal/ofa_for_all_tasks.py:43-195](]
- [modelscope/preprocessors/ofa/image_captioning.py](]
- [modelscope/preprocessors/ofa/ocr_recognition.py](]
- [modelscope/preprocessors/ofa/visual_question_answering.py](]
- [modelscope/preprocessors/ofa/visual_grounding.py](]
- [modelscope/preprocessors/ofa/visual_entailment.py](]
- [tests/pipelines/test_ofa_tasks.py](]

### OFA Task Implementations

The `OfaForAllTasks` class in ModelScope is a unified model that handles various multi-modal tasks. It registers for multiple tasks and provides task-specific inference methods:

1. `_text_gen_inference`: Used for text generation tasks like image captioning, OCR, summarization
2. `_visual_grounding_inference`: Used for locating objects in images based on text descriptions
3. `_traverse_inference`: Used for classification tasks with fixed label sets

The model determines which inference method to use based on the task type and generation strategy configured.

Sources:
- [modelscope/models/multi_modal/ofa_for_all_tasks.py:177-191](]
- [modelscope/models/multi_modal/ofa_for_all_tasks.py:283-440](]

## Diffusion Models

ModelScope provides extensive support for diffusion models, particularly for text-to-image generation tasks. It includes several fine-tuning approaches for adapting pre-trained diffusion models to specific domains or concepts.

```mermaid
flowchart TD
    subgraph "Diffusion Models Architecture"
        StableDiffusion["StableDiffusion"]
        StableDiffusionXL["StableDiffusionXL"]
        
        subgraph "Fine-tuning Approaches"
            CustomDiffusion["CustomDiffusion"]
            LoRA["LoRA (Low-Rank Adaptation)"]
            Dreambooth["Dreambooth"]
        end
        
        subgraph "Trainers"
            CustomDiffusionTrainer["CustomDiffusionTrainer"]
            LoraDiffusionTrainer["LoraDiffusionTrainer"]
            DreamboothDiffusionTrainer["DreamboothDiffusionTrainer"]
        end
        
        subgraph "Core Components"
            UNet["UNet"]
            TextEncoder["Text Encoder"]
            VAE["VAE (Variational Autoencoder)"]
            Scheduler["Noise Scheduler"]
        end
        
        CustomDiffusionTrainer -->|fine-tunes| CustomDiffusion
        LoraDiffusionTrainer -->|fine-tunes| LoRA
        DreamboothDiffusionTrainer -->|fine-tunes| Dreambooth
        
        StableDiffusion -->|contains| Core Components
        StableDiffusionXL -->|contains| Core Components
        
        CustomDiffusion -->|modifies| UNet
        CustomDiffusion -->|modifies| TextEncoder
        LoRA -->|modifies| UNet
        Dreambooth -->|modifies| UNet
        Dreambooth -->|modifies| TextEncoder
    end
```

Sources:
- [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py](]
- [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py](]
- [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py](]
- [modelscope/models/multi_modal/stable_diffusion/__init__.py](]

### Fine-tuning Approaches

1. **Custom Diffusion**: Fine-tunes the attention layers and text embeddings of a pre-trained diffusion model to learn new concepts. It modifies both the UNet's cross-attention layers and text encoder embeddings.

2. **LoRA (Low-Rank Adaptation)**: Adds low-rank matrices to the attention layers of the UNet, allowing for efficient fine-tuning with fewer parameters. The main model weights remain frozen.

3. **Dreambooth**: Personalizes diffusion models to generate images of specific subjects given a few reference images, using class-conditioning to preserve the model's prior knowledge.

Sources:
- [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:38-76](]
- [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:265-461](]
- [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py:18-94](]
- [examples/pytorch/stable_diffusion/custom/finetune_stable_diffusion_custom.py](]
- [examples/pytorch/stable_diffusion/lora/finetune_stable_diffusion_lora.py](]
- [examples/pytorch/stable_diffusion/dreambooth/finetune_stable_diffusion_dreambooth.py](]

## Multi-Modal Preprocessors

ModelScope provides specialized preprocessors for handling multi-modal data:

```mermaid
flowchart LR
    subgraph "Multi-Modal Preprocessors"
        DiffusionPreprocessor["DiffusionImageGenerationPreprocessor"]
        OfaPreprocessor["OfaPreprocessor"]
        CLIPPreprocessor["CLIPPreprocessor"]
        MPlugPreprocessor["MPlugPreprocessor"]
        HiTeAPreprocessor["HiTeAPreprocessor"]
        MplugOwlPreprocessor["MplugOwlPreprocessor"]
        VLDocPreprocessor["VLDocPreprocessor"]
    end
    
    subgraph "OFA Task Preprocessors"
        ImageCaptioningPreprocessor["OfaImageCaptioningPreprocessor"]
        OcrPreprocessor["OfaOcrRecognitionPreprocessor"]
        VisualGroundingPreprocessor["OfaVisualGroundingPreprocessor"]
        VQAPreprocessor["OfaVisualQuestionAnsweringPreprocessor"]
        EntailmentPreprocessor["OfaVisualEntailmentPreprocessor"]
        ImageClassificationPreprocessor["OfaImageClassificationPreprocessor"]
        TextClassificationPreprocessor["OfaTextClassificationPreprocessor"]
        SummarizationPreprocessor["OfaSummarizationPreprocessor"]
        ASRPreprocessor["OfaASRPreprocessor"]
    end
    
    OfaPreprocessor -->|routes to| OFA Task Preprocessors
    
    subgraph "Input Types"
        TextInput["Text Input"]
        ImageInput["Image Input"]
        AudioInput["Audio Input"]
        VideoInput["Video Input"]
    end
    
    TextInput -->|processed by| OfaPreprocessor
    TextInput -->|processed by| DiffusionPreprocessor
    TextInput -->|processed by| CLIPPreprocessor
    ImageInput -->|processed by| OfaPreprocessor
    ImageInput -->|processed by| CLIPPreprocessor
    ImageInput -->|processed by| MPlugPreprocessor
    AudioInput -->|processed by| ASRPreprocessor
    VideoInput -->|processed by| HiTeAPreprocessor
```

Sources:
- [modelscope/preprocessors/multi_modal.py:42-76](]
- [modelscope/preprocessors/multi_modal.py:82-165](]
- [modelscope/preprocessors/multi_modal.py:172-339](]
- [modelscope/preprocessors/multi_modal.py:344-442](]
- [modelscope/preprocessors/multi_modal.py:518-651](]
- [modelscope/preprocessors/multi_modal.py:656-796](]
- [modelscope/preprocessors/ofa/base.py](]

### Key Preprocessor Implementations

1. **DiffusionImageGenerationPreprocessor**: Preprocesses text and images for diffusion models. It handles image resizing, normalization, and tensor conversion.

2. **OfaPreprocessor**: A general preprocessor for OFA models that routes to task-specific preprocessors based on the specified task.

3. **CLIPPreprocessor**: Processes text and images for CLIP-based models, handling tokenization and image transformations.

4. **MPlugPreprocessor**: Processes inputs for MPlug multi-modal models.

5. **HiTeAPreprocessor**: Handles video and text inputs for HiTeA video-text tasks.

6. **MplugOwlPreprocessor**: Processes inputs for MplugOwl large multi-modal models.

Sources:
- [modelscope/preprocessors/multi_modal.py:42-79](]
- [modelscope/preprocessors/multi_modal.py:84-164](]
- [modelscope/preprocessors/multi_modal.py:172-337](]
- [modelscope/preprocessors/multi_modal.py:343-442](]
- [modelscope/preprocessors/multi_modal.py:518-652](]
- [modelscope/preprocessors/multi_modal.py:656-796](]

## Training Multi-Modal Models

ModelScope provides specialized trainers for multi-modal tasks:

### OFA Trainer

The `OFATrainer` handles training OFA models for various multi-modal tasks. It supports:
- Configuration from ModelScope model ids or local paths
- Customizable optimization strategies
- Data collation for OFA inputs
- Criterion setup for different training objectives

```python
from modelscope.metainfo import Trainers
from modelscope.trainers import build_trainer

trainer = build_trainer(
    name=Trainers.ofa,
    default_args={
        'model': 'damo/ofa_ocr-recognition_scene_base_zh',
        'train_dataset': train_dataset,
        'eval_dataset': eval_dataset,
        'work_dir': './ofa_finetuned'
    })
trainer.train()
```

Sources:
- [modelscope/trainers/multi_modal/ofa/ofa_trainer.py:35-196](]
- [modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py](]
- [tests/trainers/test_ofa_trainer.py](]

### Diffusion Model Trainers

ModelScope provides three main trainers for fine-tuning diffusion models:

1. **CustomDiffusionTrainer**: Fine-tunes diffusion models with the Custom Diffusion approach, which modifies UNet attention layers and text embeddings.

2. **LoraDiffusionTrainer**: Implements LoRA (Low-Rank Adaptation) for efficient fine-tuning of diffusion models.

3. **DreamboothDiffusionTrainer**: Implements the Dreambooth approach for personalizing diffusion models.

Example usage of `CustomDiffusionTrainer`:

```python
from modelscope.metainfo import Trainers
from modelscope.trainers import build_trainer

trainer = build_trainer(
    name=Trainers.custom_diffusion,
    default_args={
        'model': 'AI-ModelScope/stable-diffusion-v1-5',
        'train_dataset': train_dataset,
        'class_prompt': 'dog',
        'instance_prompt': 'a photo of a <new1> dog',
        'modifier_token': '<new1>',
        'work_dir': './custom_diffusion_output'
    })
trainer.train()
```

Sources:
- [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:38-756](]
- [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py:18-106](]
- [examples/pytorch/stable_diffusion/custom/finetune_stable_diffusion_custom.py](]
- [examples/pytorch/stable_diffusion/lora/finetune_stable_diffusion_lora.py](]
- [examples/pytorch/stable_diffusion/dreambooth/finetune_stable_diffusion_dreambooth.py](]
- [tests/trainers/test_custom_diffusion_trainer.py](]

## Data Processing Pipeline

```mermaid
flowchart LR
    subgraph "Multi-Modal Data Processing Pipeline"
        Input["Raw Input (Text/Image/Audio/Video)"]
        
        subgraph "Preprocessing"
            TextPreprocessing["Text Tokenization/Normalization"]
            ImagePreprocessing["Image Resizing/Normalization"]
            AudioPreprocessing["Audio Feature Extraction"]
            VideoPreprocessing["Video Frame Extraction"]
        end
        
        subgraph "ModelProcessing"
            Encoding["Multi-Modal Encoding"]
            TaskSpecificProcessing["Task-Specific Processing"]
            Generation["Output Generation"]
        end
        
        Output["Task Output"]
        
        Input -->|text| TextPreprocessing
        Input -->|image| ImagePreprocessing
        Input -->|audio| AudioPreprocessing
        Input -->|video| VideoPreprocessing
        
        TextPreprocessing -->|tokens| Encoding
        ImagePreprocessing -->|tensors| Encoding
        AudioPreprocessing -->|features| Encoding
        VideoPreprocessing -->|frames| Encoding
        
        Encoding --> TaskSpecificProcessing
        TaskSpecificProcessing --> Generation
        Generation --> Output
    end
```

Sources:
- [modelscope/preprocessors/multi_modal.py](]
- [modelscope/preprocessors/ofa/base.py:24-301](]
- [modelscope/preprocessors/ofa/utils/collate.py:9-170](]
- [modelscope/models/multi_modal/ofa_for_all_tasks.py:195-234](]

## Practical Usage Examples

### Image Captioning with OFA

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Create pipeline
img_captioning = pipeline(
    Tasks.image_captioning,
    model='damo/ofa_image-caption_coco_large_en')

# Process single image
result = img_captioning('data/test/images/image_captioning.png')
print(result['caption'])

# Batch processing
img_captioning.model.num_return_sequences = 2  # Generate multiple captions
results = img_captioning(
    [{'image': 'data/test/images/image_captioning.png'} for _ in range(3)],
    batch_size=2)
for r in results:
    print(r['caption'])
```

Sources:
- [tests/pipelines/test_ofa_tasks.py:29-59](]

### Visual Question Answering

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Create pipeline
vqa_pipe = pipeline(
    Tasks.visual_question_answering,
    model='damo/ofa_visual-question-answering_pretrain_large_en')

# Process input
image = 'data/test/images/visual_question_answering.png'
text = 'what is grown on the plant?'
result = vqa_pipe({'image': image, 'text': text})
print(result['text'])
```

Sources:
- [tests/pipelines/test_ofa_tasks.py:246-258](]

### Text-to-Image Generation with Stable Diffusion

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Create pipeline
pipe = pipeline(
    task=Tasks.text_to_image_synthesis,
    model='AI-ModelScope/stable-diffusion-v1-5')

# Generate image
output = pipe({'text': 'a photo of a cat'})
output['output_imgs'][0].save('cat.png')
```

Sources:
- [examples/pytorch/stable_diffusion/tutorial.ipynb](]

### Fine-tuning Stable Diffusion with LoRA

```python
import torch
from modelscope.metainfo import Trainers
from modelscope.models import Model
from modelscope.msdatasets import MsDataset
from modelscope.trainers import build_trainer
from modelscope.pipelines import pipeline

# Load dataset
train_dataset = MsDataset.load('buptwq/lora-stable-diffusion-finetune')

# Build model
model = Model.from_pretrained('AI-ModelScope/stable-diffusion-v1-5')

# Configure trainer
trainer = build_trainer(
    name=Trainers.lora_diffusion,
    default_args={
        'model': model,
        'train_dataset': train_dataset,
        'lora_rank': 16,
        'work_dir': './lora_output',
        'torch_type': torch.float16
    })

# Train model
trainer.train()

# Use fine-tuned model
pipe = pipeline(
    task=Tasks.text_to_image_synthesis,
    model='AI-ModelScope/stable-diffusion-v1-5',
    lora_dir='./lora_output/output')
output = pipe({'text': 'a dog'})
```

Sources:
- [examples/pytorch/stable_diffusion/lora/finetune_stable_diffusion_lora.py](]
- [examples/pytorch/stable_diffusion/lora/run_train_lora.sh](]

## Metrics and Evaluation

ModelScope provides metrics for evaluating multi-modal tasks:

1. **AccuracyMetric**: Calculates accuracy for classification tasks
2. **NedMetric**: Calculates Normalized Edit Distance for text generation tasks

These metrics can be used with the evaluation hooks in trainers to monitor training progress and evaluate model performance.

Sources:
- [modelscope/metrics/accuracy_metric.py:16-70](]
- [modelscope/metrics/ned_metric.py:14-98](]

---

