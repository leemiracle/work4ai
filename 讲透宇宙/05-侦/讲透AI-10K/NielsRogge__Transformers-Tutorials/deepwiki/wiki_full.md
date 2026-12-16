# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This wiki provides a comprehensive overview of the Transformers-Tutorials repository, which contains a collection of Jupyter notebooks demonstrating how to use various transformer models from the Hugging Face ecosystem. The repository serves as a practical guide for implementing state-of-the-art transformer models across multiple domains including Natural Language Processing (NLP), Computer Vision, Document AI, Multimodal Learning, and Audio Processing.

## Purpose and Scope

The Transformers-Tutorials repository aims to:

1. Demonstrate practical implementations of transformer models for various AI tasks
2. Provide end-to-end examples of fine-tuning pre-trained models on custom datasets
3. Show how to perform inference with pre-trained models
4. Illustrate integration with the broader Hugging Face ecosystem (Transformers, Datasets, Tokenizers, etc.)

For information about setting up your environment and using these notebooks, see [Getting Started](#2).

Sources: [README.md:3-9]()

## Repository Structure

The repository is organized by model architecture, with each notebook focusing on a specific model and task combination:

```mermaid
graph TD
    repo["Transformers-Tutorials Repository"]
    
    repo --> nlp["NLP Models"]
    repo --> vision["Vision Models"]
    repo --> doc["Document AI Models"]
    repo --> multi["Multimodal Models"]
    repo --> audio["Audio Models"]
    
    nlp --> bert["BERT (Token/Sequence Classification)"]
    nlp --> gpt["GPT Models (Text Generation)"]
    nlp --> t5["T5 (Conditional Generation)"]
    nlp --> canine["CANINE (Character-level NLP)"]
    
    vision --> vit["Vision Transformer (Classification)"]
    vision --> seg["SegFormer (Semantic Segmentation)"]
    vision --> mask["MaskFormer (Instance/Panoptic Segmentation)"]
    vision --> detr["DETR Family (Object Detection)"]
    vision --> dpt["DPT (Depth Estimation)"]
    
    doc --> layoutlm["LayoutLM Family (Document Understanding)"]
    doc --> tapas["TAPAS (Table QA)"]
    doc --> donut["Donut (Document Parsing)"]
    doc --> markuplm["MarkupLM (Web Page Understanding)"]
    
    multi --> vilt["ViLT (Vision-Language Tasks)"]
    multi --> videollava["VideoLLaVa (Video Understanding)"]
    multi --> clip["CLIP Variants (Image-Text Matching)"]
    
    audio --> ast["Audio Spectrogram Transformer"]
```

Sources: [README.md:11-137]()

## Supported Tasks

The repository covers a wide range of AI tasks across different domains:

```mermaid
graph TD
    subgraph "NLP Tasks"
        ner["Named Entity Recognition"]
        cls["Text Classification"]
        mlm["Masked Language Modeling"]
        clm["Causal Language Modeling"]
        summ["Summarization"]
    end
    
    subgraph "Vision Tasks"
        segmentation["Semantic/Instance/Panoptic Segmentation"]
        detection["Object Detection"]
        img_cls["Image Classification"]
        depth["Depth Estimation"]
    end
    
    subgraph "Document Tasks"
        doc_cls["Document Classification"]
        docqa["Document QA"]
        table_qa["Table Question Answering"]
        doc_parse["Document Parsing"]
        layout["Layout Analysis"]
    end
    
    subgraph "Multimodal Tasks"
        vqa["Visual Question Answering"]
        caption["Image/Video Captioning"]
        retrieval["Image-Text Retrieval"]
        nlvr["Natural Language Visual Reasoning"]
    end
    
    subgraph "Audio Tasks"
        audio_cls["Audio Classification"]
    end
    
    models["Transformer Models"] --> ner & cls & mlm & clm & summ
    models --> segmentation & detection & img_cls & depth
    models --> doc_cls & docqa & table_qa & doc_parse & layout
    models --> vqa & caption & retrieval & nlvr
    models --> audio_cls
```

Sources: [README.md:11-137]()

## Common Tutorial Structure

While the repository covers diverse models and tasks, most tutorials follow a similar workflow:

```mermaid
flowchart LR
    data["Dataset Loading"] --> prep["Data Preprocessing"]
    prep --> model["Load Pre-trained Model"]
    model --> train["Fine-tuning Process"]
    train --> eval["Evaluation"]
    eval --> inference["Inference Examples"]
    
    data_proc["DataProcessingTechniques"]
    train_frame["TrainingFrameworks"]
    
    data_proc --> native["torch.utils.data.Dataset"]
    data_proc --> hf_datasets["HuggingFace Datasets"]
    
    train_frame --> pytorch["Native PyTorch Loop"]
    train_frame --> lightning["PyTorch Lightning"]
    train_frame --> hf_trainer["HuggingFace Trainer"]
    train_frame --> accelerate["HuggingFace Accelerate"]
    
    data --- data_proc
    train --- train_frame
```

Sources: [README.md:171-236](), [README.md:246-300]()

## Data Processing Approaches

The repository demonstrates two primary approaches to data processing:

### Native PyTorch

Uses the standard `torch.utils.data.Dataset` class for creating custom datasets:

```
CustomTrainDataset(Dataset)
├── __init__(self, df, tokenizer)
├── __len__(self)
└── __getitem__(self, idx)
```

This approach requires implementing the dataset class and creating a corresponding `DataLoader`.

Sources: [README.md:173-226]()

### HuggingFace Datasets

Utilizes the HuggingFace Datasets library for efficient data loading and processing:

```
datasets.load_dataset()
├── Memory-mapping
├── Fast processing
└── Hub integration
```

This approach provides better memory efficiency through Apache Arrow and seamless integration with the HuggingFace ecosystem.

Sources: [README.md:235-244]()

## Training Frameworks

The tutorials showcase various training frameworks:

### Native PyTorch

```mermaid
flowchart TD
    init["Initialize Model & Optimizer"] --> device["Move to Device"]
    device --> train_loop["Training Loop"]
    train_loop --> forward["Forward Pass"]
    forward --> loss["Calculate Loss"]
    loss --> backward["Backward Pass"]
    backward --> update["Update Parameters"]
    update --> loop_back["Next Batch"]
    loop_back --> |"Next Epoch"| train_loop
    train_loop --> |"Evaluation"| eval["Evaluation Loop"]
```

Sources: [README.md:247-296]()

### Framework Comparison

| Framework | Purpose | Advantages | Example Use |
|-----------|---------|------------|------------|
| Native PyTorch | Manual training loops | Full control, Easy debugging | BERT NER, SegFormer |
| PyTorch Lightning | Training abstraction | Quick setup, Less boilerplate | ViT on CIFAR-10, Donut |
| HuggingFace Trainer | Transformer-specific training | Optimized for HF models | LayoutLMv2, TrOCR |
| HuggingFace Accelerate | Hardware abstraction | Multi-GPU/TPU support | T5 fine-tuning |

Sources: [README.md:246-300]()

## Model Categories and Example Implementations

### NLP Models

The repository includes examples for various NLP models:

- **BERT**: Fine-tuning for named entity recognition and text classification
- **T5/CodeT5**: Summarization and code documentation generation
- **CANINE**: Character-level models for text classification
- **GPT-J**: Few-shot learning and code generation

Sources: [README.md:14-16](), [README.md:19-20](), [README.md:54-55](), [README.md:102-104]()

### Vision Models

Vision models cover a range of visual understanding tasks:

- **SegFormer**: Semantic segmentation with transformer-based architecture
- **MaskFormer**: Universal image segmentation (semantic, instance, panoptic)
- **DETR Family**: Object detection with transformers (DETR, Conditional DETR, Deformable DETR)
- **Vision Transformer (ViT)**: Image classification
- **DPT/GLPN**: Depth estimation and semantic segmentation

Sources: [README.md:30-40](), [README.md:85-89](), [README.md:99-101](), [README.md:127-130]()

### Document AI Models

Document understanding models address document-specific challenges:

```mermaid
flowchart LR
    doc_models["Document AI Models"]
    
    doc_models --> layoutlm["LayoutLMForTokenClassification/
    SequenceClassification"]
    doc_models --> layoutlmv2["LayoutLMv2ForTokenClassification/
    QuestionAnswering"]
    doc_models --> layoutlmv3["LayoutLMv3ForTokenClassification"]
    doc_models --> layoutxlm["LayoutXLMForTokenClassification/
    RelationExtraction"]
    doc_models --> tapas["TapasForQuestionAnswering/
    SequenceClassification"]
    doc_models --> donut["DonutProcessor/DonutModel"]
    doc_models --> markuplm["MarkupLMForTokenClassification/
    QuestionAnswering"]
    
    layoutlm --> funsd["FUNSD Dataset (Form Understanding)"]
    layoutlm --> rvlcdip["RVL-CDIP Dataset (Document Classification)"]
    
    layoutlmv2 --> funsd
    layoutlmv2 --> rvlcdip
    layoutlmv2 --> docvqa["DocVQA Dataset (Document QA)"]
    layoutlmv2 --> cord["CORD Dataset (Receipt Understanding)"]
    
    layoutlmv3 --> funsd
    
    layoutxlm --> xfund["XFUND Dataset (Multilingual Form Understanding)"]
    
    tapas --> sqa["SQA Dataset (Sequential QA)"]
    tapas --> tabfact["TabFact Dataset (Table Verification)"]
    
    donut --> rvlcdip
    donut --> docvqa
    donut --> cord
    
    markuplm --> webqa["Web Page QA"]
```

Sources: [README.md:63-83](), [README.md:43-47](), [README.md:105-107]()

### Multimodal Models

Multimodal models combine vision and language understanding:

- **ViLT**: Visual-language tasks including VQA, image-text retrieval, and visual reasoning
- **GIT**: Image/video captioning and question answering
- **CLIP Variants**: Image-text matching and zero-shot classification
- **VideoLLaVa**: Video understanding with large language models

Sources: [README.md:119-124](), [README.md:49-51](), [README.md:131-133]()

### Audio Models

The repository also includes audio processing examples:

- **Audio Spectrogram Transformer (AST)**: Audio classification

Sources: [README.md:12-13]()

## Ecosystem Integration

The repository demonstrates integration with the broader Hugging Face ecosystem:

```mermaid
flowchart TD
    repo["Transformers-Tutorials Repository"]
    
    repo --> transformers["Transformers Library"]
    repo --> datasets["Datasets Library"]
    repo --> tokenizers["Tokenizers Library"]
    repo --> accelerate["Accelerate Library"]
    repo --> hub["Model Hub"]
    
    transformers --> model_classes["Model Classes
    (BertForTokenClassification,
    SegformerForSemanticSegmentation,
    etc.)"]
    
    transformers --> processors["Processors
    (Feature Extractors,
    Tokenizers, etc.)"]
    
    datasets --> data_loading["Dataset Loading
    & Processing"]
    
    tokenizers --> token_processing["Tokenization
    Operations"]
    
    accelerate --> training["Distributed 
    Training Support"]
    
    hub --> pretrained["Pre-trained
    Model Loading"]
    
    hub --> sharing["Model Sharing"]
```

Sources: [README.md:5-9]()

## Conclusion

The Transformers-Tutorials repository provides a comprehensive set of examples for working with transformer models across various domains. By following these tutorials, users can learn how to fine-tune pre-trained models for their specific tasks and perform inference with state-of-the-art models from the Hugging Face ecosystem.

For details on how to get started with these tutorials, see [Getting Started](#2).

Sources: [README.md:3-9]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides guidance on how to effectively use the Transformers-Tutorials repository, set up your environment, and understand the general workflow patterns across different tutorials. For a broader introduction to the repository's purpose and content overview, see [Overview](#1).

## What You'll Learn

In this guide, you'll discover:
- How to run the tutorials (both in Google Colab and locally)
- Repository organization and navigation 
- Common workflow patterns across tutorials
- Data processing techniques used throughout the notebooks
- Training framework options for fine-tuning models

Sources: [README.md:3-9]()

## Running the Tutorials

### Google Colab (Recommended)

The repository is designed primarily for running in Google Colab, which provides free GPU/TPU resources. Each tutorial has a Colab badge for one-click access:

```
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]()
```

Clicking this badge opens the notebook in Google Colab with all dependencies configured automatically.

### Local Setup

If running locally, you'll need:

```bash
# Core requirements
pip install torch transformers datasets tokenizers accelerate
```

Depending on the specific tutorial, you may need additional libraries:
- `opencv-python` (vision tutorials)
- `pytesseract` (document AI tutorials)
- `librosa` (audio tutorials)
- `pytorch-lightning` (if using PyTorch Lightning)

Sources: [README.md:5-9]()

## Repository Structure

The Transformers-Tutorials repository contains over 80 tutorial notebooks organized by model architecture and task domains:

```mermaid
graph TD
    RT["TransformersTutorials"] --> NLP["NLP_Models"]
    RT --> Vision["Vision_Models"]
    RT --> Doc["Document_AI_Models"] 
    RT --> Multi["Multimodal_Models"]
    RT --> Audio["Audio_Models"]
    
    NLP --> BERT["BertForTokenClassification 
              BertForSequenceClassification"]
    NLP --> GPT["GPTJForCausalLM"]
    NLP --> T5["T5ForConditionalGeneration"]
    NLP --> TAPAS["TapasForQuestionAnswering"]
    
    Vision --> SegFormer["SegformerForSemanticSegmentation"]
    Vision --> MaskFormer["MaskFormerForInstanceSegmentation"]
    Vision --> DETR["DetrForObjectDetection
                  DetrForSegmentation"]
    
    Doc --> LayoutLM["LayoutLMForTokenClassification
                 LayoutLMForSequenceClassification"]
    Doc --> LayoutLMv2["LayoutLMv2ForTokenClassification
                   LayoutLMv2ForQuestionAnswering"]
    Doc --> TrOCR["TrOCRForCausalLM"]
    
    Multi --> ViLT["ViltForQuestionAnswering
              ViltForImageAndTextRetrieval"]
    Multi --> VideoLLaVa["LlavaForConditionalGeneration"]
    
    Audio --> AST["ASTForAudioClassification"]
```

This diagram shows the primary model class names as they appear in the codebase, which you'll use when initializing models in your own projects.

Sources: [README.md:11-138]()

## Common Tutorial Workflow

Despite covering diverse models and tasks, the notebooks follow a consistent workflow pattern:

```mermaid
flowchart LR
    A["1. Setup & Imports"] --> B["2. Data Loading"]
    B --> C["3. Data Preprocessing"]
    C --> D["4. Model Initialization"]
    D --> E["5. Fine-tuning"]
    E --> F["6. Evaluation & Inference"]

    subgraph "Code Entities Used"
        DS["datasets.load_dataset()
        torch.utils.data.Dataset"]
        PP["PreTrainedTokenizer.encode()
        ImageProcessor.preprocess()"]
        MI["PreTrainedModel.from_pretrained()"]
        FT["model.train()
        Trainer.train()
        trainer.fit()"]
        EI["model.eval()
        model.generate()"]
    end
    
    B -.-> DS
    C -.-> PP
    D -.-> MI
    E -.-> FT
    F -.-> EI
```

This diagram maps the common workflow to the actual code constructs you'll encounter in the tutorials.

Sources: [README.md:11-138]()

## Data Processing Techniques

The tutorials demonstrate two primary approaches to data handling:

### 1. Native PyTorch Datasets

```mermaid
classDiagram
    class Dataset {
        <<torch.utils.data.Dataset>>
        +__init__(data, tokenizer)
        +__len__()
        +__getitem__(idx)
    }
    
    class CustomTrainDataset {
        +df: DataFrame
        +tokenizer: PreTrainedTokenizer
        +__init__(df, tokenizer)
        +__len__()
        +__getitem__(idx)
    }
    
    Dataset <|-- CustomTrainDataset
    
    class DataLoader {
        <<torch.utils.data.DataLoader>>
        +dataset: Dataset
        +batch_size: int
        +shuffle: bool
    }
    
    CustomTrainDataset --> DataLoader: "feeds into"
```

Example implementation pattern:

```python
class CustomTrainDataset(Dataset):
    def __init__(self, df, tokenizer):
        self.df = df
        self.tokenizer = tokenizer

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        # Process single example
        # Return tokenized/processed inputs
```

Usage:
```python
train_dataset = CustomTrainDataset(df=df, tokenizer=tokenizer)
train_dataloader = DataLoader(train_dataset, batch_size=4, shuffle=True)
```

Sources: [README.md:172-225]()

### 2. HuggingFace Datasets Library

```mermaid
flowchart LR
    A["load_dataset()"] --> B["Dataset object"]
    B --> C["dataset.map(preprocessing_fn)"]
    C --> D["train_test_split()"]
    D --> E["Use with DataLoader or Trainer"]
    
    subgraph "Common Usage Pattern"
        CP["from datasets import load_dataset
        
        dataset = load_dataset('csv', data_files={...})
        processed_dataset = dataset.map(preprocess_function)"]
    end
```

The `datasets` library offers memory-efficient data handling with Apache Arrow backend:

```python
from datasets import load_dataset

# Load from local files
dataset = load_dataset('csv', data_files={
    'train': ['train_file_1.csv', 'train_file_2.csv'],
    'test': 'test_file.csv'
})

# Preprocess all examples at once
processed_dataset = dataset.map(
    preprocess_function,
    batched=True,
    remove_columns=dataset["train"].column_names
)
```

Sources: [README.md:235-244]()

## Training Frameworks

The tutorials showcase four different training approaches:

```mermaid
graph TD
    TF["Training_Frameworks"] --> NP["Native_PyTorch"]
    TF --> PL["PyTorch_Lightning"]
    TF --> HFT["HuggingFace_Trainer"]
    TF --> HFA["HuggingFace_Accelerate"]
    
    NP --> NP_Example["model.train()
                  loss.backward()
                  optimizer.step()"]
    
    PL --> PL_Example["LightningModule
                  trainer.fit(model)"]
    
    HFT --> HFT_Example["Trainer(model=model,
                    args=args,
                    train_dataset=train_dataset)
                    trainer.train()"]
    
    HFA --> HFA_Example["accelerator.prepare(
                    model, optimizer, dataloader)
                    with accelerator.accumulate(model):
                        outputs = model(**batch)"]
```

### Native PyTorch

Complete control with manual training loop:

```python
model = BertForSequenceClassification.from_pretrained("bert-base-uncased")
optimizer = torch.optim.Adam(model.parameters(), lr=5e-5)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

for epoch in range(epochs):
    model.train()
    for batch in train_dataloader:
        batch = {k:v.to(device) for k,v in batch.items()}
        outputs = model(**batch)
        loss = outputs.loss
        loss.backward()
        optimizer.step()
        optimizer.zero_grad()
```

### HuggingFace Trainer

Specialized API for Transformer models:

```python
from transformers import Trainer, TrainingArguments

training_args = TrainingArguments(
    output_dir="./results",
    learning_rate=5e-5,
    per_device_train_batch_size=16,
    num_train_epochs=3
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset
)

trainer.train()
```

Sources: [README.md:246-300]()

## Starting with Specific Tasks

| Domain | Task | Example Tutorial |
|--------|------|-----------------|
| NLP | Named Entity Recognition | [BERT for NER](https://colab.research.google.com/github/NielsRogge/Transformers-Tutorials/blob/master/BERT/Custom_Named_Entity_Recognition_with_BERT_only_first_wordpiece.ipynb) |
| NLP | Table Question Answering | [TAPAS for QA](https://colab.research.google.com/github/NielsRogge/Transformers-Tutorials/blob/master/TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb) |
| Vision | Semantic Segmentation | [SegFormer tutorial](https://colab.research.google.com/github/NielsRogge/Transformers-Tutorials/blob/master/SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb) |
| Vision | Object Detection | [DETR tutorial](https://colab.research.google.com/github/NielsRogge/Transformers-Tutorials/blob/master/DETR/Fine_tuning_DetrForObjectDetection_on_custom_dataset_(balloon).ipynb) |
| Document AI | Document Understanding | [LayoutLMv2 tutorial](https://colab.research.google.com/github/NielsRogge/Transformers-Tutorials/blob/master/LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb) |
| Document AI | OCR | [TrOCR tutorial](https://colab.research.google.com/github/NielsRogge/Transformers-Tutorials/blob/master/TrOCR/Fine_tune_TrOCR_on_IAM_Handwriting_Database_using_Seq2SeqTrainer.ipynb) |
| Multimodal | Visual QA | [ViLT tutorial](https://colab.research.google.com/github/NielsRogge/Transformers-Tutorials/blob/master/ViLT/Fine_tuning_ViLT_for_VQA.ipynb) |

Sources: [README.md:11-138]()

## Additional Resources

- For detailed information about common architecture patterns, see [Common Architecture Patterns](#3)
- For comprehensive data processing techniques, see [Data Processing Techniques](#3.1)
- For in-depth comparison of training frameworks, see [Training Frameworks Comparison](#3.2)

Before starting with a specific tutorial, it's recommended to:
1. Check the required dependencies listed at the beginning of each notebook
2. Understand the dataset being used (many notebooks provide download instructions)
3. Be familiar with the basic concepts of the model architecture

Sources: [README.md:7-9]()

---

# Page: Common Architecture Patterns

# Common Architecture Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb](.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb)
- [README.md](README.md)
- [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb](SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb)

</details>



## Purpose and Scope

This document outlines the common architectural patterns and workflows found across the Transformers-Tutorials repository. It provides a technical overview of how the tutorials are structured, the standard processing pipelines, and the shared implementation patterns used for various transformer models. For specific information about data processing techniques, see [Data Processing Techniques](#3.1), and for detailed comparison of training frameworks, refer to [Training Frameworks Comparison](#3.2).

Sources: [README.md:5-11]()

## Standard Tutorial Structure

Across the repository, tutorials follow a consistent structural pattern regardless of the specific model or task domain. This standardized approach makes it easier to understand different model implementations while maintaining a familiar workflow.

```mermaid
flowchart LR
    subgraph "Standard Tutorial Flow"
        direction LR
        A["Data Loading"] --> B["Data Preprocessing"]
        B --> C["Model Initialization"]
        C --> D["Fine-tuning Process"]
        D --> E["Model Evaluation"]
        E --> F["Inference Demo"]
    end
```

Sources: [README.md:11-139]()

Each tutorial in the repository generally includes these components, though some inference-only tutorials may omit the training and evaluation steps. The consistency in structure allows users to quickly adapt to new model tutorials once they understand the basic pattern.

## Data Processing Patterns

The repository demonstrates two primary approaches to data processing across tutorials:

```mermaid
flowchart TD
    subgraph "Data Processing Approaches"
        direction TB
        A["Raw Data"] --> B["Processing Pipeline"]
        B --> C["Model-Ready Format"]
        
        subgraph "Implementation Options"
            D["Native PyTorch Datasets"]
            E["HuggingFace Datasets"]
        end
        
        B --- D
        B --- E
    end
```

Sources: [README.md:171-245]()

### PyTorch Dataset Implementation

The native PyTorch approach involves subclassing `torch.utils.data.Dataset` and implementing the required methods:

1. `__init__`: Initializes the dataset with input data and configuration
2. `__len__`: Returns the number of examples in the dataset
3. `__getitem__`: Returns a specific example by index, typically with model-ready encoding

This pattern is followed by creating `DataLoader` instances to handle batching, shuffling, and other data loading functionality.

Sources: [README.md:175-234]()

### HuggingFace Datasets Implementation

The alternative approach uses the HuggingFace Datasets library, which offers memory-efficient data handling through:

1. Memory-mapping to load data on demand
2. Integration with the HuggingFace hub
3. Built-in preprocessing functions and dataset transformations

Sources: [README.md:235-244]()

## Model Initialization and Adaptation Patterns

Across the repository, models follow a consistent initialization and adaptation pattern, regardless of the specific architecture.

```mermaid
flowchart TD
    subgraph "Model Initialization Pattern"
        A["Import Model Class"] --> B["Load Pre-trained Weights"]
        B --> C["Adapt Model Head"]
        C --> D["Configure for Task"]
        
        subgraph "Head Adaptation Examples"
            E["Classification Head"]
            F["Token Classification Head"]
            G["Segmentation Head"]
            H["Generation Head"]
        end
        
        C --- E & F & G & H
    end
```

Sources: [README.md:14-136]()

The pattern typically involves:

1. Importing the appropriate model class from Transformers (e.g., `BertForSequenceClassification`, `SegformerForSemanticSegmentation`)
2. Loading pre-trained weights using the `.from_pretrained()` method
3. Leveraging automatic head adaptation through the specialized model classes
4. Configuring task-specific parameters (number of labels, output types, etc.)

This approach of using specialized model classes with appropriate heads simplifies the adaptation of foundation models to specific downstream tasks.

## Training Framework Patterns

The repository demonstrates four primary training framework approaches:

```mermaid
flowchart LR
    subgraph "Training Framework Options"
        A["Native PyTorch"] 
        B["PyTorch Lightning"]
        C["HuggingFace Trainer"]
        D["HuggingFace Accelerate"]
    end
    
    E["Model Training"] --- A & B & C & D
    
    subgraph "Framework Features"
        F["Manual Control"]
        G["Abstracted Training"]
        H["Hardware Agnostic"]
        I["Domain-Specific"]
    end
    
    A --- F & H
    B --- G & H
    C --- G & H & I
    D --- F & H
```

Sources: [README.md:246-301]()

Each framework offers different levels of abstraction and functionality:

| Framework | Control Level | Abstraction | Hardware Support | Special Features |
|-----------|---------------|-------------|------------------|------------------|
| Native PyTorch | High | Low | Manual | Maximum flexibility, explicit training loop |
| PyTorch Lightning | Medium | High | Automatic | Modular, research-focused, reduced boilerplate |
| HF Trainer | Low | High | Automatic | Transformer-specific, integrated with HF ecosystem |
| HF Accelerate | High | Low | Automatic | Distributed training, maintains Python loop control |

Sources: [README.md:247-300]()

### Native PyTorch Training Pattern

The native PyTorch approach involves an explicit training loop:

1. Initialize model, optimizer, and set device
2. For each epoch:
   - Set model to training mode
   - Process batches (forward pass, loss calculation, backward pass)
   - Update model parameters
   - Set model to evaluation mode for validation
   - Calculate validation metrics

This pattern provides maximum control but requires handling many details manually.

Sources: [README.md:249-296]()

### Abstracted Training Patterns

The higher-level frameworks (PyTorch Lightning and HF Trainer) abstract the training loop:

1. Define the model class or configuration
2. Configure the trainer with parameters
3. Call the fit method with data
4. Retrieve the trained model and metrics

These approaches reduce boilerplate while maintaining flexibility for customization.

Sources: [README.md:298-299]()

## Task-Specific Architecture Patterns

The repository demonstrates distinct architectural patterns for different task categories:

```mermaid
flowchart TD
    subgraph "Task-Specific Model Head Patterns"
        A["Base Transformer Model"] --> B["Task-Specific Heads"]
        
        B --> C["Classification"]
        B --> D["Token Classification"]
        B --> E["Generation"]
        B --> F["Segmentation"]
        B --> G["Object Detection"]
        B --> H["Visual Question Answering"]
        
        subgraph "Implementation Examples"
            I["BertForSequenceClassification"]
            J["LayoutLMForTokenClassification"]
            K["T5ForConditionalGeneration"]
            L["SegformerForSemanticSegmentation"]
            M["DetrForObjectDetection"]
            N["ViltForQuestionAnswering"]
        end
        
        C --- I
        D --- J
        E --- K
        F --- L
        G --- M
        H --- N
    end
```

Sources: [README.md:12-138]()

Each task type follows specific patterns:

1. **Text Classification**: Apply pooling to encoder outputs, feed through classification head
2. **Token Classification**: Project token representations to label space
3. **Generation**: Encoder-decoder architecture with autoregressive decoding
4. **Segmentation**: Project visual features to pixel-level predictions
5. **Object Detection**: Predict bounding boxes and classes with specialized decoders
6. **Multimodal**: Combine text and visual encoders with fusion mechanisms

## Fine-tuning Pipeline Pattern

The repository exhibits a consistent fine-tuning pipeline pattern across models:

```mermaid
flowchart TD
    subgraph "Common Fine-tuning Pipeline"
        A["Dataset Preparation"] --> B["Data Preprocessing"]
        B --> C["Model Initialization"]
        C --> D["Training Loop"]
        D --> E["Evaluation"]
        E --> F["Model Saving"]
        F --> G["Inference Demo"]
        
        subgraph "Model Adaptation"
            H["Pre-trained Backbone"]
            I["Task Head Initialization"]
            J["Optimizer Configuration"]
        end
        
        C --- H & I & J
    end
```

Sources: [README.md:257-296]()

This pattern is exemplified by models like SegFormer, where:

1. A custom dataset is prepared for the target task
2. Input images and masks are preprocessed to the model's expected format
3. A pre-trained SegFormer model is loaded with weights
4. The segmentation head is initialized for the target number of classes
5. The model is trained with an appropriate optimizer and learning rate
6. The model is evaluated on validation data
7. The fine-tuned model is used for inference on new data

Sources: [README.md:99-101]()

## Inference Pattern

The repository demonstrates a consistent inference pattern across models:

```mermaid
flowchart LR
    subgraph "Standard Inference Pattern"
        A["Input Data"] --> B["Preprocessing"]
        B --> C["Model Forward Pass"]
        C --> D["Post-processing"]
        D --> E["Visualization/Output"]
        
        subgraph "Component Implementations"
            F["Processor/Feature Extractor"]
            G["Pre-trained Model"]
            H["Task-Specific Interpretation"]
        end
        
        B --- F
        C --- G
        D --- H
    end
```

Sources: [README.md:12-138]()

The inference pattern typically involves:

1. Loading input data (text, images, documents, etc.)
2. Preprocessing using the appropriate processor/tokenizer/feature extractor
3. Running the processed input through the model
4. Post-processing model outputs into human-interpretable form
5. Visualizing or storing the results

This pattern is consistent whether using BERT for text classification, SegFormer for image segmentation, or LayoutLM for document analysis.

## Ecosystem Integration Patterns

The repository demonstrates consistent integration with the Hugging Face ecosystem:

```mermaid
flowchart TD
    subgraph "HuggingFace Ecosystem Integration"
        A["Transformers-Tutorials"] --- B["Transformers Library"]
        A --- C["Datasets Library"]
        A --- D["Tokenizers"]
        A --- E["Model Hub"]
        A --- F["Accelerate"]
        
        subgraph "Implementation in Tutorials"
            G["Model Classes"]
            H["Data Loading"]
            I["Tokenization"]
            J["Pre-trained Weights"]
            K["Distributed Training"]
        end
        
        B --- G
        C --- H
        D --- I
        E --- J
        F --- K
    end
```

Sources: [README.md:5-9]()

Each tutorial leverages the HuggingFace ecosystem through:

1. Importing model classes from the Transformers library
2. Using tokenizers and feature extractors for preprocessing
3. Loading pre-trained weights from the Model Hub
4. Utilizing datasets for efficient data handling
5. Employing training utilities like the Trainer or Accelerate

This integration pattern ensures consistent implementation and leverages the optimized components of the ecosystem.

---

# Page: Data Processing Techniques

# Data Processing Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb](.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb)
- [README.md](README.md)
- [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb](SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb)

</details>



## Purpose and Scope

This document describes the various approaches to data loading and preprocessing used across the Transformers-Tutorials repository. Data processing is a critical foundation for all model training and inference tasks, serving as the bridge between raw data and the format required by transformer models. For information about training frameworks that utilize this processed data, see [Training Frameworks Comparison](#3.2).

## Overview of Data Processing Approaches

The Transformers-Tutorials repository employs two primary approaches to data processing:

1. **Native PyTorch datasets** - Creating custom dataset classes by subclassing `torch.utils.data.Dataset`
2. **HuggingFace Datasets library** - Leveraging the memory-efficient, Apache Arrow-based dataset library

These approaches are used across various model types (NLP, vision, multimodal) with task-specific preprocessing techniques.

```mermaid
flowchart TD
    raw["Raw Data"] --> |"Load"| datasets
    
    subgraph "Data Processing Methods"
        datasets --> nativePT["Native PyTorch Datasets"]
        datasets --> hfDatasets["HuggingFace Datasets"]
    end
    
    nativePT --> prep["Task-specific Preprocessing"]
    hfDatasets --> prep
    
    prep --> dl["DataLoader Creation"]
    dl --> model["Model Training/Inference"]
```

Sources: [README.md:171-244]()

## Native PyTorch Datasets

### Core Implementation Pattern

The standard approach for creating PyTorch datasets involves subclassing `torch.utils.data.Dataset` and implementing three required methods:

1. `__init__`: Initializes the dataset object with data source and preprocessing tools
2. `__len__`: Returns the number of examples in the dataset
3. `__getitem__`: Retrieves and preprocesses a specific example by index

```mermaid
classDiagram
    class torch.utils.data.Dataset {
        <<abstract>>
        +__init__(data_source, preprocessor)
        +__len__() int
        +__getitem__(idx) dict
    }
    
    class CustomDataset {
        +df/files/data: Data source
        +tokenizer/processor: Preprocessing tool
        +__init__(data_source, preprocessor)
        +__len__() int
        +__getitem__(idx) dict
    }
    
    torch.utils.data.Dataset <|-- CustomDataset
```

### Example Implementation

For text classification tasks, a typical dataset implementation looks like this:

```python
class CustomTextDataset(Dataset):
    def __init__(self, df, tokenizer):
        self.df = df
        self.tokenizer = tokenizer

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        item = self.df.iloc[idx]
        text = item['text']
        label = item['label']
        
        # Preprocess text using the tokenizer
        encoding = self.tokenizer(
            text, 
            padding="max_length", 
            max_length=128, 
            truncation=True, 
            return_tensors="pt"
        )
        
        # Remove batch dimension added by tokenizer
        encoding = {k:v.squeeze() for k,v in encoding.items()}
        
        # Add label
        encoding["label"] = torch.tensor(label)
        
        return encoding
```

The dataset is then typically instantiated and used with a DataLoader:

```python
tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")
train_dataset = CustomTextDataset(df=train_df, tokenizer=tokenizer)
train_dataloader = DataLoader(train_dataset, batch_size=16, shuffle=True)
```

Sources: [README.md:176-225]()

## HuggingFace Datasets Library

The HuggingFace Datasets library provides an alternative approach with several advantages:

1. **Memory efficiency**: Uses memory-mapping to only load data when needed
2. **Performance**: Built on Apache Arrow for fast data processing
3. **Ecosystem integration**: Works seamlessly with the HuggingFace hub
4. **Format compatibility**: Supports various data formats (CSV, JSON, Parquet, etc.)

### Loading Datasets

Datasets can be loaded from local files, remote repositories, or directly from pandas DataFrames:

```python
from datasets import load_dataset

# From local files
dataset = load_dataset('csv', data_files={
    'train': ['train_file_1.csv', 'train_file_2.csv'],
    'test': 'test_file.csv'
})

# From the HuggingFace Hub
dataset = load_dataset('glue', 'mrpc')
```

### Dataset Transformation

Once loaded, datasets can be processed using map operations that efficiently apply transformations:

```mermaid
flowchart LR
    raw["Raw Dataset"] --> |"dataset.map(tokenize_function)"| tokenized["Tokenized Dataset"]
    tokenized --> |"dataset.map(preprocess_function)"| processed["Processed Dataset"]
    processed --> |"dataset.set_format(type='torch')"| ready["PyTorch-Ready Dataset"]
```

Sources: [README.md:235-244]()

## Modality-Specific Preprocessing Techniques

The repository includes preprocessing techniques specific to different data modalities:

### Text Data Preprocessing

For NLP models, preprocessing typically involves tokenization, which converts text to token IDs:

1. **Tokenization**: Converting text to tokens
2. **Padding**: Making sequences the same length
3. **Truncation**: Cutting off sequences that are too long
4. **Special tokens**: Adding model-specific tokens like [CLS], [SEP] for BERT
5. **Attention masks**: Creating masks for padded positions

### Image Data Preprocessing

For vision models, preprocessing typically involves:

1. **Resizing**: Scaling images to a target size
2. **Normalization**: Standardizing pixel values (usually to mean 0, std 1)
3. **Data augmentation**: Applying random transformations (crop, flip, rotation)
4. **Segmentation masks**: For segmentation tasks, preprocessing label masks

### Multimodal Data Preprocessing

For models like LayoutLM, TAPAS, and ViLT, preprocessing combines multiple modalities:

```mermaid
flowchart TD
    input["Input Data"] --> split["Split by Modality"]
    
    split --> textPrep["Text Preprocessing"]
    split --> imagePrep["Image Preprocessing"]
    split --> structPrep["Structural Preprocessing"]
    
    textPrep --> combined["Combined Features"]
    imagePrep --> combined
    structPrep --> combined
    
    combined --> model["Model Input"]
    
    subgraph "Examples"
        ex1["LayoutLM: text + layout + image"]
        ex2["TAPAS: text + table structure"]
        ex3["ViLT: text + image"]
    end
```

Sources: [README.md:11-136]()

## Custom Vision Dataset Example

Looking at the SegFormer tutorials in the repository, we can see a pattern for image segmentation data processing:

### Segmentation Dataset Structure

A typical image segmentation dataset requires:
1. Images (input)
2. Segmentation masks (targets)
3. Preprocessing transformer for both inputs and targets

```mermaid
classDiagram
    class SegmentationDataset {
        +image_dir: Path to images
        +mask_dir: Path to masks
        +transform: Image transforms
        +target_transform: Mask transforms
        +__init__()
        +__len__()
        +__getitem__(idx)
    }
    
    class DataLoader {
        +dataset: SegmentationDataset
        +batch_size: int
        +shuffle: bool
        +num_workers: int
    }
    
    SegmentationDataset -- DataLoader
```

For segmentation tasks, the `__getitem__` method typically:
1. Loads both the image and its corresponding segmentation mask
2. Applies appropriate transformations to both
3. Returns a dictionary with both inputs and targets

## DataLoader Configuration

The DataLoader is responsible for batching individual examples and delivering them to the model:

```mermaid
flowchart LR
    dataset["Dataset"] --> dataloader["DataLoader"]
    dataloader --> |"batch_size=16, shuffle=True"| training["Training Loop"]
    dataloader --> |"collate_fn=custom_collate"| training
```

### Common DataLoader Parameters

The repository uses several standard configurations for DataLoaders:

| Parameter | Common Values | Purpose |
|-----------|---------------|---------|
| batch_size | 4-32 | Number of examples processed together |
| shuffle | True (training), False (validation) | Randomize example order |
| num_workers | 2-4 | Parallel data loading threads |
| pin_memory | True | Speed up data transfer to GPU |
| collate_fn | custom functions | Handle variable-sized inputs |

### Checking DataLoader Output

A common pattern in the tutorials is to inspect the first batch to verify the data format:

```python
batch = next(iter(train_dataloader))
for k, v in batch.items():
    print(k, v.shape)

# For text data: decode the input_ids to verify content
print(tokenizer.decode(batch['input_ids'][0].tolist()))
```

Sources: [README.md:226-234]()

## Conclusion

Data processing is a fundamental component of the fine-tuning workflows in the Transformers-Tutorials repository. Regardless of the approach used (native PyTorch or HuggingFace Datasets), the core pattern involves:

1. Loading raw data from files or datasets
2. Preprocessing according to model requirements
3. Batching using DataLoaders
4. Transferring to the appropriate device for training

The choice between PyTorch native datasets and HuggingFace Datasets depends on factors like dataset size, memory constraints, and integration requirements with other HuggingFace tools.

---

# Page: Training Frameworks Comparison

# Training Frameworks Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb](SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb)
- [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb](VideoLLaVa/Fine_tune_Video_LLaVa.ipynb)
- [VideoLLaVa/Inference_with_Video_LLaVa.ipynb](VideoLLaVa/Inference_with_Video_LLaVa.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive comparison of the different training frameworks used throughout the Transformers-Tutorials repository. It covers the four primary approaches to fine-tuning transformer models: Native PyTorch, PyTorch Lightning, HuggingFace Trainer, and HuggingFace Accelerate. Understanding these frameworks' differences, advantages, and use cases will help you select the most appropriate approach for your specific fine-tuning task.

For information about data processing techniques that complement these training frameworks, see [Data Processing Techniques](#3.1).

Sources: [README.md:245-301]()

## Overview of Training Frameworks

The repository demonstrates four main training frameworks for fine-tuning transformer models:

```mermaid
flowchart LR
    subgraph "Training Frameworks"
        A["Native PyTorch"] --> B["Manual control"]
        C["PyTorch Lightning"] --> D["Automated training"]
        E["HF Trainer"] --> F["Transformer-specific"]
        G["HF Accelerate"] --> H["Hardware agnostic"]
    end
```

Sources: [README.md:245-301]()

## Native PyTorch

Native PyTorch is the most fundamental approach to model training, providing complete control over the training process by requiring manual implementation of the training loop.

### Key Characteristics

```mermaid
flowchart TD
    A["Native PyTorch Training Loop"] --> B["Full control"]
    A --> C["Explicit device handling"]
    A --> D["Manual state management"]
    A --> E["Direct optimization steps"]
    A --> F["Custom evaluation logic"]
    
    subgraph "Advantages"
        B --> G["Maximum flexibility"]
        C --> H["Transparent operations"]
        D --> I["Easy debugging"]
    end
    
    subgraph "Disadvantages"
        E --> J["Verbose implementation"]
        F --> K["Repetitive boilerplate code"]
        C --> L["Manual distributed training setup"]
    end
```

### Implementation Overview

With native PyTorch, you need to manually handle:
- Model initialization and device placement
- Forward and backward passes
- Gradient calculation and optimization
- Training/evaluation mode switching
- Batch processing and loss computation

A typical training loop in PyTorch involves writing the entire training process with explicit control over each step:

1. Initialize model and optimizer
2. Set the model to training mode
3. Iterate through batches of data
4. Move data to the target device
5. Perform forward pass and compute loss
6. Backpropagate gradients
7. Update parameters with optimizer
8. Switch to evaluation mode for validation
9. Compute validation metrics

### Example Usage in the Repository

Several tutorials in the repository employ native PyTorch training loops, including the SegFormer fine-tuning notebook, which demonstrates semantic segmentation using a custom dataset.

Sources: [README.md:247-296](), [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb]()

## PyTorch Lightning

PyTorch Lightning abstracts the training loop into a more organized structure while maintaining PyTorch's flexibility.

### Key Characteristics

```mermaid
flowchart TD
    A["PyTorch Lightning Framework"] --> B["LightningModule"]
    A --> C["Trainer Object"]
    
    B --> D["training_step()"]
    B --> E["validation_step()"]
    B --> F["configure_optimizers()"]
    
    C --> G["trainer.fit()"]
    C --> H["trainer.validate()"]
    C --> I["trainer.test()"]
    
    subgraph "Benefits"
        J["Code organization"]
        K["Automatic device handling"]
        L["Built-in distributed training"]
        M["Training progress tracking"]
    end
    
    B --- J
    C --- K
    C --- L
    C --- M
```

### Implementation Overview

With PyTorch Lightning, you structure your code around:

1. A `LightningModule` class that encapsulates your model, loss function, and metrics
2. Method implementations for training, validation, and testing steps
3. A `Trainer` object that handles the execution of the training loop

This approach allows you to focus on the modeling aspects rather than training loop mechanics.

### Example Usage in the Repository

The repository contains several examples of PyTorch Lightning, including video understanding models like VideoLLaVa and document understanding models like Donut.

Sources: [README.md:298-299](), [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:90-109]()

## HuggingFace Trainer

The HuggingFace Trainer is a specialized training framework designed specifically for transformer models in the HuggingFace ecosystem.

### Key Characteristics

```mermaid
flowchart TD
    A["HuggingFace Trainer"] --> B["TrainingArguments"]
    A --> C["Model"]
    A --> D["Datasets"]
    A --> E["Tokenizer/Processor"]
    
    B --> F["Learning rates"]
    B --> G["Batch sizes"]
    B --> H["Evaluation strategy"]
    B --> I["Logging & saving"]
    
    A --> J["trainer.train()"]
    A --> K["trainer.evaluate()"]
    A --> L["trainer.predict()"]
    
    subgraph "Specialized Features"
        M["Transformer optimization"]
        N["Integration with HF Hub"]
        O["Seq2SeqTrainer variant"]
        P["Callbacks system"]
    end
    
    A --- M
    A --- N
    A --- O
    A --- P
```

### Implementation Overview

Working with HuggingFace Trainer involves:

1. Preparing your model (from HuggingFace Transformers library)
2. Creating a `TrainingArguments` object with training parameters
3. Preparing your dataset in HuggingFace format
4. Initializing the `Trainer` with these components
5. Calling `trainer.train()` to start training

The framework handles optimizations specifically designed for transformer models.

### Example Usage in the Repository

Many tutorials in the repository use the HuggingFace Trainer, particularly for NLP tasks and document understanding models like LayoutLMv2.

Sources: [README.md:299-300]()

## HuggingFace Accelerate

HuggingFace Accelerate is designed for those who prefer the control of native PyTorch but need the flexibility to run on different hardware configurations without code changes.

### Key Characteristics

```mermaid
flowchart TD
    A["HuggingFace Accelerate"] --> B["accelerator = Accelerator()"]
    B --> C["model, optimizer = accelerator.prepare(model, optimizer)"]
    B --> D["dataloader = accelerator.prepare(dataloader)"]
    
    subgraph "Native PyTorch Loop with Accelerate"
        E["for epoch in range(epochs):"]
        F["    for batch in dataloader:"]
        G["        outputs = model(**batch)"]
        H["        accelerator.backward(loss)"]
        I["        optimizer.step()"]
    end
    
    B --- E
    
    subgraph "Key Features"
        J["Mixed precision"]
        K["Multi-GPU support"]
        L["TPU compatibility"]
        M["Gradient accumulation"]
    end
    
    A --- J
    A --- K
    A --- L
    A --- M
```

### Implementation Overview

Using HuggingFace Accelerate involves:

1. Writing a standard PyTorch training loop
2. Initializing an `Accelerator` object
3. Preparing your model, optimizer, and dataloaders with the accelerator
4. Using `accelerator.backward()` instead of `loss.backward()`
5. Letting Accelerate handle device placement and distributed training

This approach gives you the control of native PyTorch with the hardware flexibility of higher-level frameworks.

### Example Usage in the Repository

The repository mentions Accelerate as an option for training, particularly for handling hardware-specific optimizations without changing the core training code.

Sources: [README.md:300-301]()

## Framework Comparison

The following table provides a side-by-side comparison of the four training frameworks:

| Feature | Native PyTorch | PyTorch Lightning | HuggingFace Trainer | HuggingFace Accelerate |
|---------|---------------|--------------------|---------------------|------------------------|
| **Control Level** | Complete | Medium | Low | High |
| **Code Verbosity** | High | Medium | Low | Medium-High |
| **Debugging Ease** | Excellent | Good | Limited | Very Good |
| **Boilerplate Required** | Extensive | Minimal | Minimal | Moderate |
| **Specialized for Transformers** | No | No | Yes | No |
| **Multi-GPU Support** | Manual | Automatic | Automatic | Automatic |
| **TPU Support** | Complex | Built-in | Built-in | Built-in |
| **Mixed Precision** | Manual | Built-in | Built-in | Built-in |
| **Progress Tracking** | Manual | Built-in | Built-in | Manual |
| **Integration with HF Hub** | Manual | Manual | Built-in | Manual |
| **Learning Curve** | Moderate | Steep initially | Gentle | Moderate |
| **Customization** | Unlimited | High | Limited | High |

Sources: [README.md:245-301]()

## Framework Selection Guide

```mermaid
flowchart TD
    A["Choose a Training Framework"] --> B{"Need maximum control?"}
    
    B -->|"Yes"| C{"Need hardware flexibility?"}
    B -->|"No"| D{"Working with transformers?"}
    
    C -->|"Yes"| E["HuggingFace Accelerate"]
    C -->|"No"| F["Native PyTorch"]
    
    D -->|"Yes"| G["HuggingFace Trainer"]
    D -->|"No"| H["PyTorch Lightning"]
    
    subgraph "Decision Factors"
        I["Control & Transparency"]
        J["Code Organization"]
        K["Hardware Requirements"]
        L["Model Type"]
        M["Development Speed"]
        N["Debugging Needs"]
    end
```

### When to Choose Each Framework:

**Native PyTorch:**
- When you need complete control over the training process
- For educational purposes to understand all components
- When debugging complex training dynamics
- When implementing novel training techniques

**PyTorch Lightning:**
- When you want well-organized, modular code
- For research projects requiring flexibility
- When you need built-in features like distributed training without the hassle
- For consistent code structure across projects

**HuggingFace Trainer:**
- When working specifically with transformer models
- For rapid development without boilerplate
- When leveraging HuggingFace's model hub and ecosystem
- For standardized training of popular model architectures

**HuggingFace Accelerate:**
- When you want control of native PyTorch but need hardware flexibility
- For scaling existing PyTorch code to multiple devices
- When working in environments with changing hardware availability
- For advanced setups like mixed precision training without complexity

Sources: [README.md:245-301]()

## Examples of Framework Usage in the Repository

### Native PyTorch Example

The repository contains numerous examples of native PyTorch training loops, such as in the SegFormer fine-tuning notebook. Here's how the approach is typically structured:

1. Define dataset and dataloader
2. Initialize model from pretrained checkpoint
3. Set up optimizer and learning rate scheduler
4. Implement manual training loop with explicit device management
5. Handle evaluation and model saving

This approach provides complete transparency into the training process.

### PyTorch Lightning Example

The VideoLLaVa fine-tuning notebook demonstrates PyTorch Lightning usage, where the code is organized around:

1. A `LightningModule` subclass that encapsulates model logic
2. Training, validation, and testing steps defined as methods
3. A `Trainer` object that handles execution
4. Callbacks for early stopping and checkpointing

This approach provides a clean separation of concerns between model logic and training infrastructure.

### HuggingFace Trainer Example

Several notebooks in the repository utilize the HuggingFace Trainer for fine-tuning, particularly for NLP and document understanding tasks. The typical pattern includes:

1. Loading a pretrained model
2. Preparing datasets in the expected format
3. Defining `TrainingArguments` with hyperparameters
4. Creating a `Trainer` instance with model, args, and datasets
5. Calling `trainer.train()` to execute training

This streamlined approach minimizes boilerplate code, especially for standard transformer model training.

### HuggingFace Accelerate Example

While explicit Accelerate examples are limited in the repository, the README explains how it would be integrated into a native PyTorch training loop:

1. Import and initialize an `Accelerator`
2. Prepare model, optimizer, and dataloaders with the accelerator
3. Use the accelerator for backward passes
4. Let Accelerate handle device-specific operations

This approach maintains the control of native PyTorch while addressing hardware compatibility challenges.

Sources: [README.md:245-301](), [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb](), [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:90-109]()

## Integration with HuggingFace Ecosystem

```mermaid
flowchart LR
    subgraph "HuggingFace Ecosystem"
        A["Transformers Library"] --- B["Model Hub"]
        A --- C["Datasets Library"]
        A --- D["Tokenizers"]
        A --- E["Evaluate"]
    end
    
    subgraph "Training Frameworks"
        F["Native PyTorch"] --- G["Direct API Calls"]
        H["PyTorch Lightning"] --- I["LightningModule with HF Models"]
        J["HuggingFace Trainer"] --- K["Deep Integration"]
        L["HuggingFace Accelerate"] --- M["Compatible with All HF Tools"]
    end
    
    A --> F
    A --> H
    A --> J
    A --> L
    
    B --> F & H & J & L
    C --> F & H & J & L
    D --> F & H & J & L
    E --> F & H & J & L
```

All four training frameworks can be used with the HuggingFace ecosystem, but with different levels of integration:

- **Native PyTorch**: Manual integration through direct API calls
- **PyTorch Lightning**: Models and tokenizers from HuggingFace wrapped in Lightning modules
- **HuggingFace Trainer**: Native integration with all HuggingFace components
- **HuggingFace Accelerate**: Designed to work seamlessly with existing HuggingFace workflows

Sources: [README.md:5-10](), [README.md:245-301]()

## Conclusion

The Transformers-Tutorials repository demonstrates multiple approaches to training transformer models, each with its own strengths:

- **Native PyTorch** offers maximum control and transparency at the cost of verbosity
- **PyTorch Lightning** provides organization and built-in features while maintaining flexibility
- **HuggingFace Trainer** streamlines transformer-specific training with minimal code
- **HuggingFace Accelerate** enables hardware-agnostic training while preserving native PyTorch control

Your choice of framework should align with your specific needs regarding control, ease of use, and hardware requirements. For most transformer-based tasks, the HuggingFace Trainer offers the best balance of convenience and performance, while more complex or custom tasks may benefit from the flexibility of PyTorch Lightning or the control of native PyTorch with Accelerate.

Sources: [README.md:245-301]()

---

# Page: NLP Models and Tasks

# NLP Models and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb](.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the Natural Language Processing (NLP) models and tasks covered in the Transformers-Tutorials repository. It outlines the key NLP model architectures, the tasks they can address, and the implementation patterns used in the tutorials. For information about vision models and tasks, see [Vision Models and Tasks](#5), and for multimodal models, see [Multimodal Models and Tasks](#7).

## NLP Model Families in the Repository

The repository demonstrates several prominent NLP model families from the Hugging Face Transformers library:

```mermaid
graph TD
    subgraph "NLP Model Families"
        bert["BERT Family"]
        gpt["GPT Family"]
        t5["T5 Family"]
        tapas["TAPAS"]
        canine["CANINE"]
        luke["LUKE"]
    end

    bert --> bertbase["BertForTokenClassification\nBertForSequenceClassification"]
    gpt --> gptj["GPTJForCausalLM"]
    t5 --> t5cond["T5ForConditionalGeneration\nCodeT5"]
    tapas --> tapasqa["TapasForQuestionAnswering\nTapasForSequenceClassification"]
    canine --> canineseq["CanineForSequenceClassification"]
    luke --> lukeent["LukeForEntityPairClassification"]

    style bert fill:#f9f9f9,stroke:#333
    style gpt fill:#f9f9f9,stroke:#333
    style t5 fill:#f9f9f9,stroke:#333
    style tapas fill:#f9f9f9,stroke:#333
    style canine fill:#f9f9f9,stroke:#333
    style luke fill:#f9f9f9,stroke:#333
```

Sources: [README.md:14-16, 54-55, 102-107]

### BERT (Bidirectional Encoder Representations from Transformers)

BERT is a transformer-based model pretrained on masked language modeling and next sentence prediction tasks. The repository demonstrates its use for:

1. **Named Entity Recognition** using `BertForTokenClassification`
2. **Text Classification** using `BertForSequenceClassification`

BERT's bidirectional architecture makes it particularly effective for understanding context in both directions.

Sources: [README.md:14-16], [Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:14-36]

### GPT (Generative Pre-trained Transformer)

The repository includes tutorials for GPT-J-6B, demonstrating:

1. **Few-shot learning**
2. **Code generation**
3. **Causal language modeling**

Unlike BERT, GPT models are unidirectional (left-to-right) and are particularly suited for text generation tasks.

Sources: [README.md:54-55]

### T5 (Text-to-Text Transfer Transformer)

T5 treats all NLP tasks as text-to-text problems. The repository shows:

1. **Summarization** with `T5ForConditionalGeneration`
2. **Code summarization** with CodeT5

Sources: [README.md:102-104]

### TAPAS (Table Parser)

TAPAS extends BERT to understand tables and text jointly:

1. **Table Question Answering** with `TapasForQuestionAnswering`
2. **Table Fact Verification** with `TapasForSequenceClassification`

Sources: [README.md:105-107]

## Common NLP Tasks

The repository demonstrates various NLP tasks across different model architectures:

```mermaid
graph TD
    subgraph "NLP Tasks by Input/Output Type"
        tokclass["Token Classification Tasks"]
        seqclass["Sequence Classification Tasks"]
        qa["Question Answering Tasks"]
        gen["Generation Tasks"]
    end

    tokclass --> ner["Named Entity Recognition\n(BERT, LUKE)"]
    seqclass --> txtclass["Text Classification\n(BERT, CANINE)"]
    seqclass --> tab["Table Fact Verification\n(TAPAS)"]
    qa --> tabqa["Table Question Answering\n(TAPAS)"]
    qa --> relext["Relation Extraction\n(LUKE)"]
    gen --> sum["Summarization\n(T5)"]
    gen --> lm["Language Modeling\n(GPT-J)"]
    gen --> codegen["Code Generation\n(GPT-J, CodeT5)"]

    style tokclass fill:#f9f9f9,stroke:#333
    style seqclass fill:#f9f9f9,stroke:#333
    style qa fill:#f9f9f9,stroke:#333
    style gen fill:#f9f9f9,stroke:#333
```

Sources: [README.md:14-17, 54-55, 61-63, 102-107]

### Token-Level Tasks

Token-level tasks require predictions for each token (word or subword) in a sequence:

#### Named Entity Recognition (NER)

NER involves identifying and classifying named entities in text into predefined categories like person, organization, location, etc.

The repository demonstrates NER with BERT using the IOB (Inside-Outside-Beginning) tagging scheme:

```
Sentence: "Barack Obama was born in Hawaii."
Tags:     [B-PERS, I-PERS, O,   O,   O, B-GEO, O]
```

The `BertForTokenClassification` model outputs probability distributions for each token's label, usually using a linear layer on top of BERT's contextual embeddings.

Sources: [Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:132-141]

### Sequence-Level Tasks

Sequence-level tasks involve making predictions for an entire text sequence:

#### Text Classification

Text classification involves categorizing text into predefined classes. The repository demonstrates:

- Binary classification (e.g., sentiment analysis)
- Multi-label classification

These tasks typically use the `[CLS]` token's representation from the final layer for classification.

Sources: [README.md:16]

### Generation Tasks

Generation tasks involve producing new text based on input:

#### Summarization

The repository demonstrates text summarization using T5, including:
- News article summarization
- Code documentation generation

Sources: [README.md:102-104]

#### Causal Language Modeling

Causal language modeling predicts the next token based on previous tokens, demonstrated with GPT-J for:
- Text completion
- Code generation
- Few-shot learning scenarios

Sources: [README.md:54-55]

## NLP Fine-tuning Pipeline

The repository demonstrates a common pattern for fine-tuning NLP models on custom datasets:

```mermaid
flowchart LR
    subgraph "NLP Fine-tuning Pipeline"
        A["Data Preparation"] --> B["Tokenization"]
        B --> C["Dataset Creation"]
        C --> D["Model Initialization"]
        D --> E["Training Loop"]
        E --> F["Evaluation"]
        F --> G["Inference"]
    end
    
    subgraph "Data Processing Challenges"
        tok["Tokenization Challenges"]
        align["Label Alignment"]
        pad["Padding & Truncation"]
    end
    
    B --- tok
    B --- align
    B --- pad
```

Sources: [Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:879-1135]

### Tokenization and Label Alignment

A key challenge in NLP, especially for token classification tasks like NER, is aligning labels with wordpiece tokens. The repository demonstrates several strategies:

1. **Label Propagation**: Propagating the original word's label to all its wordpieces
2. **First Wordpiece Only**: Assigning labels only to the first wordpiece of each word
3. **Special Labeling**: Using special labels for non-first wordpieces

```python
# Example of tokenize_and_preserve_labels function from the repository
def tokenize_and_preserve_labels(sentence, text_labels, tokenizer):
    """
    Tokenizes each word one at a time to preserve the correct label 
    for each subword. Slower but more accurate.
    """
    tokenized_sentence = []
    labels = []

    for word, label in zip(sentence.split(), text_labels.split(",")):
        # Tokenize the word and count # of subwords
        tokenized_word = tokenizer.tokenize(word)
        n_subwords = len(tokenized_word)

        # Add the tokenized word to the final tokenized word list
        tokenized_sentence.extend(tokenized_word)

        # Add the same label to the new list of labels `n_subwords` times
        labels.extend([label] * n_subwords)

    return tokenized_sentence, labels
```

Sources: [Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:1031-1057]

### Dataset Creation for NLP Tasks

The repository demonstrates creating PyTorch datasets for NLP tasks:

```python
class dataset(Dataset):
    def __init__(self, dataframe, tokenizer, max_len):
        self.len = len(dataframe)
        self.data = dataframe
        self.tokenizer = tokenizer
        self.max_len = max_len
        
    def __getitem__(self, index):
        # Tokenize and prepare input data with labels
        sentence = self.data.sentence[index]  
        word_labels = self.data.word_labels[index]
        tokenized_sentence, labels = tokenize_and_preserve_labels(
            sentence, word_labels, self.tokenizer
        )
        
        # Add special tokens and corresponding labels
        tokenized_sentence = ["[CLS]"] + tokenized_sentence + ["[SEP]"]
        labels.insert(0, "O")  # for [CLS] token
        labels.insert(-1, "O") # for [SEP] token

        # Truncate or pad to max_len
        # Convert tokens to ids and labels to label_ids
        # Create attention mask
        
        return {
            'ids': torch.tensor(ids, dtype=torch.long),
            'mask': torch.tensor(attn_mask, dtype=torch.long),
            'targets': torch.tensor(label_ids, dtype=torch.long)
        }
```

Sources: [Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:1086-1134]

## Evaluation Metrics for NLP Tasks

Different NLP tasks require different evaluation metrics:

### Token Classification (e.g., NER)

For token classification tasks, the repository uses:
- Per-tag precision, recall, and F1 score
- Micro and macro averages

The `seqeval` library is used to compute these metrics at the entity level rather than the token level.

```python
from seqeval.metrics import classification_report
print(classification_report(labels, predictions))

# Example output:
#           precision    recall  f1-score   support
#
#      org       0.72      0.58      0.64      6531
#      per       0.75      0.79      0.77      5196
#      geo       0.79      0.92      0.85     11232
#      gpe       0.94      0.92      0.93      3293
#      tim       0.87      0.81      0.84      4360
#
# micro avg      0.80      0.81      0.80     30612
# macro avg      0.80      0.81      0.80     30612
```

Sources: [Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:2340-2342]

### Sequence Classification

For sequence classification tasks, commonly used metrics include:
- Accuracy
- Precision, recall, F1 score (especially for imbalanced datasets)
- ROC AUC (for binary classification)

### Generation Tasks

For generation tasks like summarization, metrics can include:
- ROUGE (Recall-Oriented Understudy for Gisting Evaluation)
- BLEU (Bilingual Evaluation Understudy)
- METEOR

## Training Frameworks for NLP Models

The repository demonstrates multiple approaches to training NLP models:

```mermaid
graph TD
    subgraph "Training Frameworks"
        pytorch["Native PyTorch"]
        lightning["PyTorch Lightning"]
        hftrainer["HuggingFace Trainer"]
        accelerate["HuggingFace Accelerate"]
    end
    
    pytorch --> train["Manual Training Loop\nwith Optimizer, Loss"]
    lightning --> modules["LightningModule\nwith Train/Val Steps"]
    hftrainer --> config["TrainingArguments\nwith Model & Dataset"]
    accelerate --> distributed["Distributed Training\nwith Native PyTorch"]
    
    style pytorch fill:#f9f9f9,stroke:#333
    style lightning fill:#f9f9f9,stroke:#333
    style hftrainer fill:#f9f9f9,stroke:#333
    style accelerate fill:#f9f9f9,stroke:#333
```

Sources: [README.md:246-300]

### Native PyTorch Training

The repository demonstrates the basic PyTorch training loop pattern:

```python
# Example training loop structure
def train(epoch):
    model.train()
    for batch in training_loader:
        # Move data to device
        ids = batch['ids'].to(device)
        mask = batch['mask'].to(device)
        targets = batch['targets'].to(device)
        
        # Forward pass
        loss, logits = model(input_ids=ids, attention_mask=mask, labels=targets)
        
        # Compute metrics
        predictions = torch.argmax(logits.view(-1, model.num_labels), axis=1)
        
        # Backward pass
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
```

Sources: [Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:1942-1993]

### HuggingFace Trainer

The repository also shows using the HuggingFace Trainer API, which simplifies training:

```python
# HuggingFace Trainer approach (conceptual example)
from transformers import Trainer, TrainingArguments

training_args = TrainingArguments(
    output_dir="./results",
    num_train_epochs=3,
    per_device_train_batch_size=16,
    evaluation_strategy="epoch"
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset
)

trainer.train()
```

Sources: [README.md:299-300]

## Conclusion

The NLP models and tasks in the Transformers-Tutorials repository demonstrate the versatility of transformer-based architectures for natural language processing. From token-level tasks like named entity recognition to sequence-level classification and text generation, the tutorials provide practical examples using state-of-the-art models from the Hugging Face ecosystem.

---

# Page: BERT for Named Entity Recognition

# BERT for Named Entity Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb](.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb)
- [BERT/Custom_Named_Entity_Recognition_with_BERT.ipynb](BERT/Custom_Named_Entity_Recognition_with_BERT.ipynb)
- [BERT/Custom_Named_Entity_Recognition_with_BERT_only_first_wordpiece.ipynb](BERT/Custom_Named_Entity_Recognition_with_BERT_only_first_wordpiece.ipynb)

</details>



This wiki page explains how to use BERT (Bidirectional Encoder Representations from Transformers) for Named Entity Recognition (NER) tasks using the Transformers library. Named Entity Recognition is a task that identifies and classifies entities in text such as people, locations, organizations, and more.

## Introduction

Named Entity Recognition is implemented as a token classification task where each token (word or subword) in a sentence is classified with an entity label. The approach uses a pre-trained BERT model with a token classification head on top. This document covers how to:

1. Understand and process IOB-tagged NER data
2. Handle wordpiece tokenization challenges for NER
3. Fine-tune a BERT model for token classification
4. Evaluate and use the model for predictions

## Named Entity Recognition Concepts

Named Entity Recognition typically uses the IOB (Inside-Outside-Beginning) tagging format:

- **B-XXX**: Marks the **Beginning** of an entity of type XXX
- **I-XXX**: Marks tokens **Inside** an entity of type XXX
- **O**: Marks tokens that are **Outside** any entity

For example, in "Barack Obama was born in Hawaii", the tags would be [B-PERS, I-PERS, O, O, O, B-GEO].

The dataset used in the tutorial contains the following entity types:

| Entity Type | Description | Example |
|-------------|-------------|---------|
| geo | Geographical entity | London, Alps |
| org | Organization | Google, United Nations |
| per | Person | Barack Obama, John |
| gpe | Geopolitical entity | United States, Germany |
| tim | Time indicator | 2022, January, Monday |

Sources: [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:133-137]()

## The Token-Label Alignment Challenge

A key challenge in NER with BERT is the mismatch between tokenization schemes:

1. **NER datasets**: Typically annotated at the word level
2. **BERT**: Uses wordpiece tokenization that can split words into multiple subwords

For example, "Washington" might be tokenized as ["Wash", "##ing", "##ton"]. The repository offers solutions to this mismatch:

### Token-Label Alignment Diagram

```mermaid
graph TD
    input["Input: 'Washington visited Hawaii'"] --> originalTags["Original Tags: 'B-per O B-geo'"]
    input --> bertTokens["BERT Tokens: 'Wash ##ing ##ton visited Ha ##waii'"]
    originalTags --> alignment["tokenize_and_preserve_labels()"]
    bertTokens --> alignment
    alignment --> alignedTags["Aligned Tags: 'B-per B-per B-per O B-geo B-geo'"]
```

Sources: [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:1012-1019](), [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:1031-1057]()

The repository implements a `tokenize_and_preserve_labels` function that handles this alignment by propagating the original word label to all its wordpieces:

```mermaid
flowchart TD
    input["Input Word & Label"] --> tokenize["Tokenize Word with BERT Tokenizer"]
    tokenize --> countTokens["Count Number of Subwords (n_subwords)"]
    countTokens --> extendTokens["Add Tokenized Word to Final List"]
    countTokens --> extendLabels["Add Same Label n_subwords Times"]
    extendTokens --> complete["Return Aligned Tokens & Labels"]
    extendLabels --> complete
```

Sources: [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:1031-1057]()

## Architecture and Data Flow

### BERT NER System Architecture

```mermaid
graph TD
    inputText["Input Text"] --> tokenizer["BertTokenizer.from_pretrained()"]
    tokenizer --> inputIds["input_ids"]
    tokenizer --> attentionMask["attention_mask"]
    inputIds --> model["BertForTokenClassification"]
    attentionMask --> model
    model --> outputs["Model Outputs"]
    outputs --> loss["loss"]
    outputs --> logits["logits[batch_size, seq_length, num_labels]"]
    logits --> predictions["NER Tag Predictions"]
```

Sources: [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:78-83](), [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:1002]()

### Data Processing Pipeline

```mermaid
flowchart LR
    rawData["NER Dataset CSV"] --> dataFrame["pandas DataFrame"]
    dataFrame --> cleanup["Remove Rare Entity Types"]
    cleanup --> processData["Process Data (fillna, group by sentence)"]
    processData --> tagMapping["Create labels_to_ids & ids_to_labels Dictionaries"]
    processData --> splitData["Train/Test Split (80/20)"]
    tagMapping --> customDataset["Custom dataset Class"]
    splitData --> trainingSet["training_set (dataset Instance)"]
    splitData --> testingSet["testing_set (dataset Instance)"]
    customDataset --> trainingSet
    customDataset --> testingSet
    trainingSet --> trainingLoader["training_loader (DataLoader)"]
    testingSet --> testingLoader["testing_loader (DataLoader)"]
```

Sources: [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:238-240](), [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:470-472](), [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:580-582](), [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:706-711](), [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:760-762](), [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:1173-1182]()

## Implementation Details

### Custom Dataset Class

The repository defines a custom `dataset` class that inherits from PyTorch's `Dataset`. This class:

1. Takes dataframe, tokenizer, and max_len as inputs
2. Implements the `__getitem__` method to:
   - Extract sentence and word labels
   - Call `tokenize_and_preserve_labels` to align tokens and labels
   - Add special tokens ([CLS], [SEP]) and their labels
   - Handle padding/truncation to max_len
   - Create attention mask
   - Convert tokens to input IDs
   - Convert labels to numeric indices using labels_to_ids

```mermaid
graph TD
    init["__init__(dataframe, tokenizer, max_len)"] --> getitem["__getitem__(index)"]
    getitem --> sentence["Get sentence & word_labels"]
    sentence --> tokenize["tokenize_and_preserve_labels()"]
    tokenize --> specialTokens["Add Special Tokens (CLS, SEP)"]
    specialTokens --> truncatePad["Truncate/Pad to max_len"]
    truncatePad --> attentionMask["Create Attention Mask"]
    attentionMask --> convertIds["Convert Tokens to IDs"]
    convertIds --> convertLabels["Convert Labels to Indices"]
    convertLabels --> returnDict["Return Dictionary with 'ids', 'mask', 'targets'"]
```

Sources: [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:1086-1134]()

### Model Configuration

The model is initialized from a pre-trained BERT with a token classification head:

```python
model = BertForTokenClassification.from_pretrained(
    'bert-base-uncased',
    num_labels=len(labels_to_ids),
    output_attentions=False,
    output_hidden_states=False
)
```

Where:
- `num_labels`: Number of NER labels to predict (11 in this example)
- `output_attentions`: Whether to return attention weights
- `output_hidden_states`: Whether to return all hidden states

Sources: [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:1481-1482]()

## Training Process

### Training Pipeline

```mermaid
flowchart TD
    dataLoaders["training_loader, testing_loader"] --> modelInit["Initialize BertForTokenClassification"]
    modelInit --> optimizer["AdamW Optimizer"]
    optimizer --> scheduler["Learning Rate Scheduler"]
    scheduler --> trainingLoop["Training Loop"]
    trainingLoop --> forwardPass["Forward Pass (Get Loss)"]
    forwardPass --> backprop["Backward Pass"]
    backprop --> optimizerStep["Optimizer Step"] 
    optimizerStep --> schedulerStep["Scheduler Step"]
    schedulerStep --> evaluation["Evaluation on Testing Set"]
    evaluation --> metrics["Calculate Accuracy Metrics"]
```

Sources: [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:1431-1442]()

### Training Parameters

Key training parameters include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| MAX_LEN | 128 | Maximum sequence length |
| TRAIN_BATCH_SIZE | 4 | Batch size for training |
| VALID_BATCH_SIZE | 2 | Batch size for validation |
| EPOCHS | 1 | Number of training epochs (increased in practice) |
| LEARNING_RATE | 1e-05 | Learning rate for optimizer |
| MAX_GRAD_NORM | 10 | Maximum gradient norm for gradient clipping |

Sources: [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:996-1001]()

## Design Decisions

The repository presents different approaches to handle the token-label alignment challenge:

1. **Full Wordpiece Labeling**: Propagate the original word label to all its wordpieces (implemented in `Custom_Named_Entity_Recognition_with_BERT.ipynb`)
2. **First Wordpiece Labeling**: Only label the first wordpiece of each word and use a special label for subsequent pieces (implemented in `Custom_Named_Entity_Recognition_with_BERT_only_first_wordpiece.ipynb`)

Sources: [.ipynb_checkpoints/Custom_Named_Entity_Recognition_with_BERT-checkpoint.ipynb:1031-1057](), [BERT/Custom_Named_Entity_Recognition_with_BERT_only_first_wordpiece.ipynb:543-559]()

## Inference and Usage

Once trained, the model can be used for prediction as follows:

1. Tokenize the input text
2. Pass the tokens through the model
3. Convert the predicted label indices back to NER tags
4. Align the predictions with the original words

```mermaid
graph TD
    inputText["Input Text"] --> tokenize["BertTokenizer"]
    tokenize --> model["BertForTokenClassification"]
    model --> predictions["Prediction Indices"]
    predictions --> convert["Convert to NER Tags"]
    convert --> align["Align with Original Words"]
    align --> finalOutput["Final NER Output"]
```

## Conclusion

This implementation demonstrates how to effectively use BERT for Named Entity Recognition by solving the token-label alignment challenge. The approach can be extended to other token classification tasks and different transformer models available in the Hugging Face Transformers library.

---

# Page: TAPAS for Table Question Answering

# TAPAS for Table Question Answering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TAPAS/Evaluating_TAPAS_on_the_Tabfact_test_set.ipynb](TAPAS/Evaluating_TAPAS_on_the_Tabfact_test_set.ipynb)
- [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb](TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb)

</details>



## Purpose and Scope

This document explains TAPAS (TAbular PArSing), a transformer-based model for question answering over tables. It details how TAPAS represents tables, processes queries, and generates answers by selecting cells and performing aggregations. This page focuses on the technical aspects of working with TAPAS in the Transformers-Tutorials repository, including data preparation and model fine-tuning for sequential table question answering tasks.

Sources: [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb:531-545]()

## Overview of TAPAS Architecture

TAPAS extends the BERT architecture to process tables and answer questions about tabular data. The model incorporates two key modifications:

1. **Table-specific token type embeddings**: TAPAS uses extended token type embeddings that encode tabular structure
2. **Classification heads**: A cell selection head and an optional aggregation head are added on top of the base model

```mermaid
flowchart TD
    subgraph "TAPAS Model Architecture"
        input["Table + Question Input"] --> tokenizer["TapasTokenizer"]
        tokenizer --> model["TapasModel (BERT-based)"]
        model --> cell["Cell Selection Head"]
        model --> agg["Aggregation Head (optional)"]
        cell --> output["Selected Cell Answers"]
        agg --> aggout["Aggregated Answer (sum/count/avg)"]
    end
```

Sources: [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb:531-542]()

## Token Type Embeddings

Unlike regular BERT which uses a single token type embedding dimension, TAPAS uses a 7-dimensional token type embedding that encodes the table structure:

1. **Segment ID**: Distinguishes question tokens (0) from table tokens (1)
2. **Column ID**: Indicates which column a token belongs to
3. **Row ID**: Indicates which row a token belongs to
4. **Previous Answer**: Marks tokens that were part of an answer to a previous question
5. **Column Rank**: Encodes the rank of numeric columns
6. **Column Inverse Rank**: Inverse rank for numeric columns 
7. **Numeric Value**: Identifies numeric value tokens

This encoding allows TAPAS to understand tabular structure directly within the transformer architecture.

```mermaid
flowchart LR
    subgraph "Token Type IDs (7-dimensional)"
        seg["Segment ID"] 
        col["Column ID"]
        row["Row ID"]
        prev["Previous Answer"]
        rank["Column Rank"]
        invrank["Inverse Rank"]
        num["Numeric Value"]
    end

    input["Table + Question"] --> tokenizer["TapasTokenizer"]
    tokenizer --> tokens["Tokenized Input"]
    tokenizer --> types["Token Type IDs"]
    
    types --> seg & col & row & prev & rank & invrank & num
```

Sources: [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb:651-697]()

## Input Processing and Training

TAPAS processes table question answering as follows:

1. **Table and question processing**: The table and question are flattened into a sequence
2. **Token type ID generation**: The tokenizer creates 7-dimensional token type IDs
3. **Cell selection**: The model predicts which cells answer the question
4. **Aggregation (optional)**: The model predicts if an aggregation operation should be applied

For sequential questions (conversational QA), previous answers are encoded in the "prev_label" token type.

```mermaid
flowchart TD
    subgraph "TAPAS Training Pipeline"
        table["Table Data"] --> flatten["Flatten Table + Question"]
        question["Question"] --> flatten
        flatten --> encode["Encode with TapasTokenizer"]
        prevans["Previous Answers (for sequential QA)"] --> encode
        encode --> forward["Forward Pass through Model"]
        forward --> loss["Calculate Loss (Cell Selection + Aggregation)"]
        loss --> update["Update Model Parameters"]
    end
```

Sources: [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb:1974-2016]()

## Working with Sequential Questions

TAPAS supports conversational question answering about tables through its handling of sequential questions:

1. The model tracks previous questions and answers within a conversation
2. Previous answers are encoded in the token type embeddings (prev_label dimension)
3. This allows the model to handle follow-up questions with pronouns or contextual references

When fine-tuning, sequential questions must be processed in order, with previous answers properly encoded.

```mermaid
flowchart TD
    subgraph "Sequential Question Processing"
        q1["First Question"] --> p1["Process First Question"]
        p1 --> a1["First Answer"]
        a1 --> prev["Store as Previous Answer"]
        q2["Second Question"] --> p2["Process Second Question"]
        prev --> p2
        p2 --> a2["Second Answer"]
        a2 --> update["Update Previous Answer"]
        q3["Third Question"] --> p3["Process Third Question"]
        update --> p3
    end
```

Sources: [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb:1720-1960]()

## Dataset Preparation

To prepare datasets for TAPAS, follow these steps:

1. **Table parsing**: Convert tables to a format that can be processed (pandas DataFrames)
2. **Question parsing**: Prepare questions and their corresponding answers
3. **Answer annotation**: Identify the cell coordinates and text that answer each question
4. **Sequential grouping**: Group questions that form a conversational sequence

For the SQA dataset, this involves:

```mermaid
flowchart TD
    subgraph "SQA Dataset Preparation"
        csv["CSV Table Files"] --> parse["Parse Table Data"]
        qa["Question-Answer Pairs"] --> coords["Parse Answer Coordinates"]
        qa --> text["Parse Answer Text"]
        parse & coords & text --> combine["Combine Table + Questions + Answers"]
        combine --> group["Group by Conversation Sequence"]
        group --> dataset["PyTorch Dataset"]
    end
```

Sources: [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb:688-707](), [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb:842-881]()

## PyTorch Dataset Implementation

When implementing a PyTorch dataset for TAPAS, special care must be taken to handle sequential questions properly:

1. For the first question in a sequence, encode it normally
2. For subsequent questions, encode the current and previous question together to set the prev_label token types correctly
3. Return the appropriately encoded features for each question

```python
# Simplified example of dataset __getitem__ method
def __getitem__(self, idx):
    item = self.df.iloc[idx]
    table = pd.read_csv(item.table_file).astype(str)
    
    if item.position != 0:  # Not the first question in sequence
        previous_item = self.df.iloc[idx-1]
        # Encode with previous Q/A to set prev_labels
        encoding = self.tokenizer(
            table=table, 
            queries=[previous_item.question, item.question],
            answer_coordinates=[previous_item.answer_coordinates, item.answer_coordinates],
            answer_text=[previous_item.answer_text, item.answer_text],
            return_tensors="pt"
        )
        # Use the second item in batch (current question)
        encoding = {key: val[-1] for key, val in encoding.items()}
    else:  # First question in sequence
        encoding = self.tokenizer(
            table=table,
            queries=item.question,
            answer_coordinates=item.answer_coordinates,
            answer_text=item.answer_text,
            return_tensors="pt"
        )
        # Remove batch dimension
        encoding = {key: val.squeeze(0) for key, val in encoding.items()}
        
    return encoding
```

Sources: [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb:1983-2016]()

## Fine-tuning Process

Fine-tuning TAPAS for table question answering involves:

1. **Pre-trained initialization**: Start with a pre-trained TAPAS model
2. **Cell selection head**: Add a randomly initialized cell selection head on top
3. **Sequential processing**: Ensure questions in a sequence are processed in order with proper prev_label encoding
4. **Loss computation**: Train using a combination of cell selection loss and optionally aggregation loss

The fine-tuning process maintains the pre-trained weights while adapting the model to the specific QA task.

```mermaid
flowchart TD
    subgraph "TAPAS Fine-tuning Pipeline"
        pretrained["Pre-trained TAPAS Model"] --> init["Initialize Model"]
        init --> add["Add Cell Selection Head"]
        sqa["SQA Dataset"] --> dataloader["Create DataLoader"]
        add --> finetune["Fine-tune Model"]
        dataloader --> finetune
        finetune --> eval["Evaluate Model"]
        eval --> save["Save Fine-tuned Model"]
    end
```

Sources: [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb:542-545]()

## Token Type IDs in Practice

A key aspect of TAPAS is its use of token type IDs to encode table structure. When working with the model, understanding how these are generated and used is essential:

```mermaid
flowchart LR
    subgraph "TAPAS Encoding Components"
        input_ids["input_ids [batch_size, seq_len]"]
        token_type_ids["token_type_ids [batch_size, seq_len, 7]"]
        attention_mask["attention_mask [batch_size, seq_len]"]
        labels["labels [batch_size, seq_len]"]
        numeric_values["numeric_values [batch_size, seq_len]"]
        numeric_values_scale["numeric_values_scale [batch_size, seq_len]"]
    end
    
    tokenizer["TapasTokenizer"] --> input_ids & token_type_ids & attention_mask & labels & numeric_values & numeric_values_scale
    tokenizer --> model["TapasForQuestionAnswering"]
```

For sequential questions, the prev_label dimension (index 3) of token_type_ids is particularly important, as it marks which tokens were part of a previous answer.

Sources: [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb:1596-1607](), [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb:1720-1960]()

## Conclusion

TAPAS provides a powerful approach to table question answering by embedding tabular structure directly into the transformer architecture. Its ability to handle sequential questions makes it particularly suitable for conversational table QA scenarios. The implementation in the Transformers-Tutorials repository demonstrates how to prepare data, fine-tune the model, and use it effectively for sequential question answering tasks like SQA.

Sources: [TAPAS/Fine_tuning_TapasForQuestionAnswering_on_SQA.ipynb:531-545](), [README.md:105-107]()

---

# Page: Vision Models and Tasks

# Vision Models and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb](SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb)

</details>



## Purpose and Scope

This page provides an overview of the computer vision models and tasks covered in the Transformers-Tutorials repository. It documents the various vision transformer architectures, their capabilities, and how to use them for tasks like image segmentation, object detection, depth estimation, and image classification. For information about natural language processing models, see [NLP Models and Tasks](#4), and for multimodal vision-language models, see [Multimodal Models and Tasks](#7).

Sources: [README.md:1-141]()</code>

## Vision Models Overview

The repository includes tutorials and examples for a diverse range of vision transformer models, each designed for specific computer vision tasks. These models leverage the attention mechanism to process image data in novel ways compared to traditional convolutional approaches.

```mermaid
flowchart TD
    subgraph "Vision Models in Repository"
        segmentation["Segmentation Models"]
        detection["Object Detection Models"]
        depth["Depth Estimation Models"]
        classification["Classification Models"]
        other["Other Vision Models"]
    end

    segmentation --> segformer["SegFormer
    (Semantic Segmentation)"]
    segmentation --> maskformer["MaskFormer
    (Semantic/Panoptic Segmentation)"]
    segmentation --> mask2former["Mask2Former
    (Universal Image Segmentation)"]
    segmentation --> oneformer["OneFormer
    (Universal Image Segmentation)"]
    segmentation --> upernet["UPerNet
    (Semantic Segmentation)"]
    segmentation --> sam["SAM
    (Segment Anything Model)"]
    segmentation --> groupvit["GroupViT
    (Zero-shot Segmentation)"]
    segmentation --> clipseg["CLIPSeg
    (Zero-shot Segmentation)"]

    detection --> detr["DETR
    (Object Detection)"]
    detection --> cdetr["Conditional DETR
    (Object Detection)"]
    detection --> ddetr["Deformable DETR
    (Object Detection)"]
    detection --> yolos["YOLOS
    (Object Detection)"]

    depth --> dpt["DPT
    (Depth Estimation)"]
    depth --> glpn["GLPN
    (Depth Estimation)"]

    classification --> vit["Vision Transformer
    (Image Classification)"]
    classification --> convnext["ConvNeXT
    (Image Classification)"]
    classification --> dino["DINO
    (Self-supervised Vision)"]

    other --> videomae["VideoMAE
    (Video Classification)"]
    other --> vitmae["ViTMAE
    (Self-supervised Vision)"]
    other --> imagegpt["ImageGPT
    (Image Generation)"]
    other --> perceiver["Perceiver
    (Generic Transformer)"]
```

Sources: [README.md:21-137]()</code>

## Key Vision Tasks

The tutorials in the repository cover a wide range of computer vision tasks, each addressed by specific models. Below is a breakdown of the main tasks and the corresponding models:

| Task | Description | Key Models |
|------|-------------|------------|
| Semantic Segmentation | Classifying each pixel in an image into a predefined category | SegFormer, UPerNet |
| Instance Segmentation | Detecting and delineating each distinct object of interest | MaskFormer, Mask2Former |
| Panoptic Segmentation | Combining semantic and instance segmentation | MaskFormer, OneFormer |
| Object Detection | Identifying objects in images and locating them with bounding boxes | DETR, Conditional DETR, Deformable DETR, YOLOS |
| Depth Estimation | Predicting the distance of each pixel from the camera | DPT, GLPN |
| Image Classification | Assigning a class label to an entire image | Vision Transformer (ViT), ConvNeXT |
| Zero-shot Segmentation | Segmenting objects without specific training on target classes | GroupViT, CLIPSeg |
| Video Classification | Classifying the content of video sequences | VideoMAE, X-CLIP |

Sources: [README.md:21-137]()</code>

## Model Architectures and Capabilities

### Segmentation Models

Segmentation models in the repository are primarily transformer-based architectures that excel at pixel-level predictions.

```mermaid
flowchart LR
    subgraph "Segmentation Model Architecture"
        input["Input Image"] --> backbone["Transformer Backbone"]
        backbone --> decoder["Segmentation Decoder"]
        decoder --> output["Prediction Map"]
    end

    subgraph "Model Types"
        segformer["SegFormerForSemanticSegmentation
        Hierarchical Transformer + Lightweight MLP"]
        maskformer["MaskFormer
        Per-segment Mask Classification"]
        oneformer["OneFormer
        Unified Architecture for All Segmentation Types"]
    end

    segformer -.- backbone
    maskformer -.- decoder
    oneformer -.- output
```

#### SegFormer

SegFormer is a hierarchical Transformer-based model designed for semantic segmentation. It combines the strengths of Transformers for global context modeling with an efficient design for dense prediction.

Key features:
- Hierarchical Transformer encoder that produces multi-scale features
- Lightweight MLP decoder that aggregates information from different layers
- Efficient architecture for real-time segmentation tasks

Tutorial examples:
- Inference with SegFormer for semantic segmentation
- Fine-tuning SegFormer on custom datasets

Sources: [README.md:99-101]()</code>

#### MaskFormer and Mask2Former

MaskFormer reframes segmentation as a mask classification problem. Instead of predicting a class for each pixel, it predicts a set of binary masks, each associated with a class label.

Key features:
- Per-segment mask prediction rather than per-pixel classification
- Capable of unified approach to semantic, instance, and panoptic segmentation
- Mask2Former extends this approach with improved performance

Tutorial examples:
- Inference with MaskFormer for semantic and panoptic segmentation
- Fine-tuning MaskFormer on custom datasets
- Inference with Mask2Former for universal image segmentation

Sources: [README.md:83-87]()</code>

### Object Detection Models

The repository includes several Transformer-based object detection models, primarily built around the DETR (DEtection TRansformer) architecture.

```mermaid
flowchart TD
    subgraph "DETR Architecture Family"
        input["Input Image"] --> backbone["CNN Backbone + Position Embedding"]
        backbone --> transformer["Transformer Encoder-Decoder"]
        transformer --> prediction["Prediction Heads"]
        prediction --> boxes["Bounding Boxes"]
        prediction --> classes["Class Predictions"]
    end

    subgraph "Variants"
        detr["DetrForObjectDetection
        Original DETR Architecture"]
        cdetr["ConditionalDetrForObjectDetection
        Conditional Cross-attention"]
        ddetr["DeformableDetrForObjectDetection
        Multi-scale Deformable Attention"]
        yolos["YolosForObjectDetection
        Pure Transformer Approach"]
    end

    detr -.- transformer
    cdetr -.- transformer
    ddetr -.- transformer
    yolos -.- backbone
```

#### DETR and Variants

DETR (DEtection TRansformer) introduced an end-to-end approach to object detection using Transformers, eliminating the need for hand-designed components like non-maximum suppression.

Key variants:
- Original DETR: First end-to-end Transformer model for object detection
- Conditional DETR: Improves convergence with conditional cross-attention
- Deformable DETR: Enhances efficiency with deformable attention mechanisms
- YOLOS: A pure Transformer approach inspired by Vision Transformer

Tutorial examples:
- Inference with various DETR models
- Fine-tuning DETR variants on custom datasets
- Evaluating performance on benchmark datasets

Sources: [README.md:30-35]()</code>

### Depth Estimation Models

The repository includes transformer-based models for monocular depth estimation, which predict the distance of each pixel from the camera in a single image.

Key models:
- DPT (Dense Prediction Transformer): Utilizes Vision Transformer features for dense depth prediction
- GLPN (Global-Local Path Network): Combines global context with local details for accurate depth estimation

Tutorial examples:
- Inference with DPT for monocular depth estimation
- Inference with GLPN for depth estimation

Sources: [README.md:36-38]()</code>

### Image Classification Models

Vision Transformer (ViT) and related models demonstrate the application of transformer architectures to image classification tasks.

Key models:
- Vision Transformer (ViT): Pure transformer approach for image classification
- ConvNeXT: Modernized CNN inspired by transformer designs
- DINO: Self-supervised Vision Transformer

Tutorial examples:
- Inference with ViT for image classification
- Fine-tuning ViT on CIFAR-10 using PyTorch Lightning
- Fine-tuning ViT using the 🤗 Trainer

Sources: [README.md:127-130]()</code>

## Common Usage Patterns

### Inference Workflow

Most vision models in the repository follow a similar inference pattern:

```mermaid
flowchart LR
    subgraph "Vision Model Inference Pipeline"
        img["Load Image"] --> feature["Feature Extractor/Processor"]
        feature --> model["Load Pre-trained Model"]
        model --> infer["Make Predictions"]
        infer --> post["Post-processing"]
        post --> vis["Visualization"]
    end

    subgraph "Model-specific Components"
        segprocessor["SegformerImageProcessor"]
        maskprocessor["MaskFormerImageProcessor"]
        detrprocessor["DetrImageProcessor"]
        vitprocessor["ViTImageProcessor"]
    end

    segprocessor -.- feature
    maskprocessor -.- feature
    detrprocessor -.- feature
    vitprocessor -.- feature
```

Key components:
1. **Image Loading**: Reading the image from file using PIL, OpenCV, or similar libraries
2. **Image Processing**: Converting the image to the format expected by the model using the appropriate feature extractor or processor
3. **Model Loading**: Instantiating the pre-trained model from the Hugging Face Hub
4. **Inference**: Passing the processed image through the model to get predictions
5. **Post-processing**: Converting raw model outputs to a usable format (e.g., segmentation masks, bounding boxes)
6. **Visualization**: Displaying or saving the results

Sources: [README.md:99-100]()</code>

### Fine-tuning Workflow

Fine-tuning vision models follows a common pattern across the repository:

```mermaid
flowchart TD
    subgraph "Fine-tuning Pipeline"
        data["Prepare Dataset"] --> preprocess["Define Preprocessing"]
        preprocess --> loader["Create DataLoader"]
        loader --> model["Initialize Pre-trained Model"]
        model --> train["Train/Fine-tune Model"]
        train --> eval["Evaluate Model"]
        eval --> save["Save Model"]
    end

    subgraph "Training Frameworks"
        pytorch["Native PyTorch"]
        lightning["PyTorch Lightning"]
        trainer["🤗 Trainer"]
    end

    pytorch -.- train
    lightning -.- train
    trainer -.- train
```

Key steps:
1. **Dataset Preparation**: Creating a custom dataset class that inherits from `torch.utils.data.Dataset`
2. **Preprocessing**: Defining transformations using the appropriate processor for the model
3. **DataLoader Creation**: Setting up mini-batch loading and processing
4. **Model Initialization**: Loading a pre-trained model with a modified head if necessary
5. **Training Loop**: Implementing the training code using native PyTorch, PyTorch Lightning, or the Hugging Face Trainer
6. **Evaluation**: Measuring performance on a validation set
7. **Model Saving**: Persisting the fine-tuned model for later use

Sources: [README.md:171-300]()</code>

## Example: Fine-tuning SegFormer

The repository includes a detailed example of fine-tuning SegFormer on a custom dataset, which demonstrates many of the common patterns for vision model fine-tuning.

```mermaid
flowchart TD
    subgraph "SegFormer Fine-tuning Workflow"
        data["Custom Dataset"] --> preprocess["Data Preprocessing"]
        preprocess --> split["Train/Val Split"]
        split --> processor["SegformerImageProcessor"]
        processor --> dataset["Create Dataset Class"]
        dataset --> loader["DataLoader Creation"]
        loader --> model["Initialize SegformerForSemanticSegmentation"]
        model --> optimizer["Define Optimizer/Scheduler"]
        optimizer --> train["Training Loop"]
        train --> eval["Evaluation"]
        eval --> save["Save Model"]
    end

    subgraph "Dataset Components"
        images["Image Files"]
        masks["Segmentation Masks"]
        classes["Class Mapping"]
    end

    images -.- data
    masks -.- data
    classes -.- preprocess
```

Key implementation aspects:
1. **Custom Dataset**: A PyTorch Dataset class handling image-mask pairs
2. **Preprocessing**: Using `SegformerImageProcessor` to normalize images and resize masks
3. **Model Initialization**: Loading pre-trained SegFormer with a task-specific segmentation head
4. **Training Loop**: Implementing forward pass, loss calculation, backward pass, and optimization
5. **Evaluation**: Computing performance metrics like mean IoU (Intersection over Union)

This pattern can be adapted to other vision models by substituting the appropriate model class and processor.

Sources: [README.md:99-101]()</code>

## Data Processing for Vision Models

Vision models in the repository utilize specific data processing techniques to handle image data effectively.

### Feature Extractors and Processors

Each vision model family typically has its own processor class that handles the transformation of raw images into the format expected by the model:

| Model Family | Processor Class | Key Functions |
|--------------|----------------|--------------|
| SegFormer | `SegformerImageProcessor` | Normalization, resizing, pixel masking |
| MaskFormer | `MaskFormerImageProcessor` | Image preprocessing, mask format conversion |
| DETR | `DetrImageProcessor` | Image normalization, target formatting |
| Vision Transformer | `ViTImageProcessor` | Resizing, normalization, pixel scaling |

The processors handle:
- Resizing images to the expected resolution
- Normalizing pixel values
- Converting segmentation masks to the appropriate format
- Preparing target labels for training
- Batching images for efficient processing

Sources: [README.md:171-234]()</code>

### Custom Dataset Implementation

Vision models typically use a PyTorch Dataset implementation that:
1. Manages access to image and annotation files
2. Applies the appropriate processor to images
3. Formats annotations (segmentation masks, bounding boxes, labels) for training
4. Handles image-annotation pairs during loading

Example of a typical dataset class structure:

```python
class SegmentationDataset(Dataset):
    def __init__(self, image_files, mask_files, processor):
        self.image_files = image_files
        self.mask_files = mask_files
        self.processor = processor

    def __len__(self):
        return len(self.image_files)

    def __getitem__(self, idx):
        image = Image.open(self.image_files[idx])
        mask = Image.open(self.mask_files[idx])
        
        # Apply processor to prepare inputs for the model
        processed = self.processor(
            images=image, 
            segmentation_maps=mask, 
            return_tensors="pt"
        )
        
        # Remove batch dimension
        inputs = {k: v.squeeze(0) for k, v in processed.items()}
        
        return inputs
```

Sources: [README.md:175-199]()</code>

## Training Approaches

The repository demonstrates three main approaches to training vision models:

1. **Native PyTorch**: Full control over the training loop with manual implementation of forward pass, loss calculation, gradient calculation, and parameter updates.

2. **PyTorch Lightning**: A more organized approach that abstracts the training loop into a LightningModule, handling device placement, distributed training, and other training utilities.

3. **Hugging Face Trainer**: A high-level API specifically designed for fine-tuning transformer models, which abstracts most of the training boilerplate while supporting features like mixed precision training.

The choice depends on the level of control needed and the complexity of the training setup.

Sources: [README.md:246-300]()</code>

## Performance Considerations

When working with vision transformer models, consider these performance aspects:

1. **Memory Usage**: Vision transformers often have high memory requirements due to self-attention operations on image patches. Use batch size appropriately based on available GPU memory.

2. **Inference Speed**: Many vision transformers are computationally intensive. For real-time applications, consider using efficient variants or models specifically designed for inference speed.

3. **Training Resources**: Fine-tuning vision transformers typically requires GPU acceleration. The repository examples are designed to work on standard GPU resources like those available in Google Colab.

4. **Model Size**: Vision transformer model sizes vary widely. Choose an appropriate model based on your resource constraints and accuracy requirements:
   - Smaller models: SegFormer-B0, MaskFormer with ResNet backbone
   - Larger models: SegFormer-B5, Mask2Former with Swin Transformer backbone

Sources: [README.md:1-141]()</code>

## Conclusion

The Transformers-Tutorials repository provides comprehensive examples of working with transformer-based vision models for a variety of tasks. The tutorials cover both inference and fine-tuning, making them valuable resources for applying these models to custom datasets and problems. For more detailed information about specific vision models, see the dedicated pages like [SegFormer for Image Segmentation](#5.1) and [MaskFormer for Segmentation Tasks](#5.2).

Sources: [README.md:1-141]()</code>

---

# Page: SegFormer for Image Segmentation

# SegFormer for Image Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb](SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb)

</details>



## Purpose and Scope

This documentation covers the implementation and fine-tuning of SegFormer models for semantic image segmentation using the Hugging Face Transformers library. It provides a detailed explanation of the SegFormer architecture, its components, and the process of fine-tuning the model on custom datasets as demonstrated in the Transformers-Tutorials repository. For information about other segmentation models like MaskFormer, see [MaskFormer for Segmentation Tasks](#5.2).

## 1. Introduction to SegFormer

SegFormer is a transformer-based model designed specifically for semantic segmentation tasks. It combines the strengths of both transformers and CNNs, offering a simple yet effective architecture that achieves competitive performance without requiring complex decoder designs.

Key features of SegFormer include:

- Hierarchical transformer encoder that generates multi-scale features
- Efficient Mix Transformer (MiT) backbone
- Lightweight All-MLP decoder for fusing multi-level features
- No need for positional encoding or complex decoding mechanisms

The model achieves strong performance across various semantic segmentation benchmarks including ADE20K, Cityscapes, and COCO-Stuff.

Sources: [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb]()

## 2. SegFormer Architecture

SegFormer consists of two main components: a hierarchical transformer encoder (MiT) and a lightweight decoder head.

```mermaid
flowchart TD
    subgraph "SegFormer Model Architecture"
        input["Input Image"] --> encoder
        
        subgraph encoder["Hierarchical Transformer Encoder (MiT)"]
            stage1["Stage 1: Patch Embedding + Efficient Attention"]
            stage2["Stage 2: Patch Merging + Efficient Attention"]
            stage3["Stage 3: Patch Merging + Efficient Attention"]
            stage4["Stage 4: Patch Merging + Efficient Attention"]
            
            stage1 --> stage2
            stage2 --> stage3
            stage3 --> stage4
        end
        
        f1["Feature Map 1 (1/4)"] -.-> stage1
        f2["Feature Map 2 (1/8)"] -.-> stage2
        f3["Feature Map 3 (1/16)"] -.-> stage3
        f4["Feature Map 4 (1/32)"] -.-> stage4
        
        subgraph decoder["All-MLP Decoder"]
            mlp_modules["MLP Modules for Feature Unification"]
            concat["Feature Concatenation"]
            fuse["MLP for Feature Fusion"]
            upsample["Upsampling to Original Resolution"]
            
            mlp_modules --> concat
            concat --> fuse
            fuse --> upsample
        end
        
        f1 --> mlp_modules
        f2 --> mlp_modules
        f3 --> mlp_modules
        f4 --> mlp_modules
        
        upsample --> output["Segmentation Map"]
    end
```

### 2.1 Hierarchical Transformer Encoder (MiT)

The Mix Transformer (MiT) encoder processes the input image through multiple stages, each with a different resolution:

1. **Stage 1**: Initial patch embedding followed by transformer blocks
2. **Stage 2-4**: Patch merging to reduce resolution followed by transformer blocks

Each stage outputs feature maps at different resolutions (1/4, 1/8, 1/16, and 1/32 of the original image size), providing multi-scale representations.

### 2.2 Efficient Attention Mechanism

SegFormer uses an efficient attention implementation with several key optimizations:

- Sequence reduction process (patch merging)
- Removal of positional encoding
- Use of overlapped patch embedding

### 2.3 All-MLP Decoder

The lightweight decoder consists of:

1. MLP layers to unify the channel dimensions of multi-level features
2. Upsampling of each feature map to 1/4 resolution
3. Concatenation of unified features
4. Final MLP layers to fuse features and generate segmentation predictions

This simple decoder design effectively combines hierarchical features without complex operations.

Sources: [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb]()

## 3. SegFormer Variants

SegFormer comes in different sizes, trading off between performance and computational efficiency:

| Model | Parameters | Layers | Hidden Sizes | Heads | Typical Use Case |
|-------|------------|--------|--------------|-------|------------------|
| MiT-B0 | 3.7M | [2, 2, 2, 2] | [32, 64, 160, 256] | [1, 2, 5, 8] | Resource-constrained environments |
| MiT-B1 | 14M | [2, 2, 2, 2] | [64, 128, 320, 512] | [1, 2, 5, 8] | Mobile applications |
| MiT-B2 | 25M | [3, 4, 6, 3] | [64, 128, 320, 512] | [1, 2, 5, 8] | Balanced performance |
| MiT-B3 | 45M | [3, 4, 18, 3] | [64, 128, 320, 512] | [1, 2, 5, 8] | High accuracy requirements |
| MiT-B4 | 62M | [3, 8, 27, 3] | [64, 128, 320, 512] | [1, 2, 5, 8] | State-of-the-art performance |
| MiT-B5 | 82M | [3, 6, 40, 3] | [64, 128, 320, 512] | [1, 2, 5, 8] | Highest accuracy needs |

The variants primarily differ in the number of transformer layers, with larger models having more layers especially in the middle stages to capture more complex features.

Sources: [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb]()

## 4. Fine-tuning Pipeline

The process of fine-tuning SegFormer on a custom dataset follows these main steps:

```mermaid
flowchart LR
    subgraph "SegFormer Fine-tuning Pipeline"
        A["Dataset Preparation"] --> B["Data Preprocessing"]
        B --> C["Model Initialization"]
        C --> D["Training Loop"]
        D --> E["Evaluation"]
        E --> F["Inference"]
    end
```

### 4.1 Dataset Preparation

For semantic segmentation, the dataset requires:
- Input images
- Corresponding pixel-level segmentation masks
- Class mapping for the segmentation task

The dataset should be structured to provide:
- A training set for model training
- A validation set for monitoring performance
- A test set for final evaluation (optional)

### 4.2 Data Preprocessing

Semantic segmentation typically requires specific preprocessing steps:

1. **Image transforms**:
   - Resizing to a consistent dimension
   - Normalization using ImageNet mean and standard deviation
   - Data augmentation techniques (random cropping, flipping, etc.)

2. **Mask processing**:
   - Converting class labels to the appropriate format
   - Ensuring alignment with the input images

### 4.3 Model Initialization

SegFormer models can be initialized from pre-trained weights to leverage transfer learning:

```python
# Example model initialization
from transformers import SegformerForSemanticSegmentation

# Initialize model with pre-trained weights
model = SegformerForSemanticSegmentation.from_pretrained(
    "nvidia/mit-b0",  # Pre-trained backbone
    num_labels=num_classes,  # Number of segmentation classes
    ignore_mismatched_sizes=True  # Allow fine-tuning with different output dimensions
)
```

The model consists of two main components:
- `segformer` encoder (MiT backbone)
- `decode_head` for segmentation output

### 4.4 Training Process

The training loop typically involves:

1. **Forward pass**:
   - Passing batches of images through the model
   - Computing the predicted segmentation maps

2. **Loss calculation**:
   - Cross-entropy loss for multi-class segmentation
   - Optionally combined with auxiliary losses like dice loss

3. **Optimization**:
   - Backpropagation of gradients
   - Parameter updates using optimizers like AdamW
   - Learning rate scheduling for better convergence

```python
# Example training loop structure
optimizer = AdamW(model.parameters(), lr=learning_rate)
scheduler = get_scheduler(...)

for epoch in range(num_epochs):
    model.train()
    for batch in train_dataloader:
        outputs = model(**batch)
        loss = outputs.loss
        loss.backward()
        optimizer.step()
        scheduler.step()
        optimizer.zero_grad()
```

### 4.5 Evaluation

Evaluation metrics for semantic segmentation typically include:

- **Mean Intersection over Union (mIoU)**: The primary metric measuring the overlap between predicted and ground truth segmentation
- **Pixel Accuracy**: The percentage of correctly classified pixels
- **Class-wise IoU**: IoU calculated per class

Sources: [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb]()

## 5. Implementation in Transformers Library

The Hugging Face Transformers library provides a complete implementation of SegFormer:

```mermaid
classDiagram
    class SegformerConfig {
        +num_channels: int
        +num_encoder_blocks: List[int]
        +depths: List[int]
        +hidden_sizes: List[int]
        +patch_sizes: List[int]
        +decoder_hidden_size: int
        +num_labels: int
    }
    
    class SegformerModel {
        +encoder: SegformerEncoder
        +forward(pixel_values)
    }
    
    class SegformerEncoder {
        +patch_embeddings: ModuleList
        +block_encoders: ModuleList
        +forward(pixel_values)
    }
    
    class SegformerForSemanticSegmentation {
        +segformer: SegformerModel
        +decode_head: SegformerDecodeHead
        +forward(pixel_values, labels)
    }
    
    class SegformerDecodeHead {
        +linear_c: ModuleList
        +linear_fuse: Linear
        +batch_norm: BatchNorm2d
        +dropout: Dropout
        +classifier: Linear
        +forward(encoder_hidden_states)
    }
    
    SegformerConfig <-- SegformerModel
    SegformerModel <-- SegformerForSemanticSegmentation
    SegformerEncoder <-- SegformerModel
    SegformerForSemanticSegmentation *-- SegformerDecodeHead
```

### 5.1 Key Classes

1. **SegformerConfig**: Configuration class that stores model parameters
2. **SegformerModel**: Base model that outputs raw features from the encoder
3. **SegformerEncoder**: Implementation of the MiT hierarchical transformer encoder
4. **SegformerDecodeHead**: The lightweight All-MLP decoder for segmentation
5. **SegformerForSemanticSegmentation**: Complete model for semantic segmentation tasks

### 5.2 Using Pre-trained Models

The Transformers library provides several pre-trained SegFormer models:

| Model ID | Description |
|----------|-------------|
| `nvidia/segformer-b0-finetuned-ade-512-512` | MiT-B0 fine-tuned on ADE20K |
| `nvidia/segformer-b1-finetuned-ade-512-512` | MiT-B1 fine-tuned on ADE20K |
| `nvidia/segformer-b2-finetuned-ade-512-512` | MiT-B2 fine-tuned on ADE20K |
| `nvidia/segformer-b3-finetuned-ade-512-512` | MiT-B3 fine-tuned on ADE20K |
| `nvidia/segformer-b4-finetuned-ade-512-512` | MiT-B4 fine-tuned on ADE20K |
| `nvidia/segformer-b5-finetuned-ade-512-512` | MiT-B5 fine-tuned on ADE20K |
| `nvidia/mit-b0` | MiT-B0 backbone (encoder only) |
| `nvidia/mit-b1` | MiT-B1 backbone (encoder only) |
| `nvidia/mit-b2` | MiT-B2 backbone (encoder only) |
| `nvidia/mit-b3` | MiT-B3 backbone (encoder only) |
| `nvidia/mit-b4` | MiT-B4 backbone (encoder only) |
| `nvidia/mit-b5` | MiT-B5 backbone (encoder only) |

These pre-trained models can be used as starting points for fine-tuning on custom datasets.

Sources: [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb]()

## 6. Inference and Visualization

After fine-tuning, the model can be used for inference on new images:

### 6.1 Inference Pipeline

```mermaid
flowchart TD
    subgraph "SegFormer Inference Pipeline"
        A["Input Image"] --> B["Preprocessing"]
        B --> C["Model Forward Pass"]
        C --> D["Postprocessing"]
        D --> E["Visualization"]
    end
```

1. **Image Preprocessing**:
   - Resize image to model's expected dimensions
   - Normalize pixel values
   - Convert to tensor format

2. **Model Forward Pass**:
   - Pass processed image through the model
   - Obtain logits or probabilities for each pixel

3. **Postprocessing**:
   - Apply argmax to get class predictions
   - Resize prediction map to original image dimensions

4. **Visualization**:
   - Apply color mapping to segmentation map
   - Overlay on original image or display side-by-side

### 6.2 Example Inference Code

```python
# Example inference
from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor
import torch
from PIL import Image

# Load model and processor
model = SegformerForSemanticSegmentation.from_pretrained("path/to/fine-tuned/model")
processor = SegformerImageProcessor.from_pretrained("nvidia/mit-b0")

# Load image
image = Image.open("test_image.jpg")

# Preprocess
inputs = processor(images=image, return_tensors="pt")

# Forward pass
with torch.no_grad():
    outputs = model(**inputs)
    logits = outputs.logits

# Get predicted segmentation map
seg_map = logits.argmax(dim=1)[0]

# Visualize results
# Convert segmentation map to image and apply color mapping
```

Sources: [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb]()

## 7. Best Practices for Fine-tuning

When fine-tuning SegFormer on custom datasets, consider these best practices:

### 7.1 Model Selection

- For smaller datasets or resource-constrained environments, use smaller variants (B0, B1)
- For high-accuracy requirements, use larger variants (B4, B5)
- Consider the trade-off between model size and inference speed

### 7.2 Training Strategies

| Parameter | Recommended Value | Notes |
|-----------|-------------------|-------|
| Learning Rate | 6e-5 to 1e-4 | Use linear warmup followed by polynomial decay |
| Batch Size | 8-16 | Adjust based on available GPU memory |
| Training Duration | 40,000-80,000 steps | Depends on dataset size |
| Weight Decay | 0.01 | Helps prevent overfitting |
| Optimizer | AdamW | Works well with transformers |
| Data Augmentation | Crop, flip, color jitter | Improves generalization |

### 7.3 Training Optimizations

1. **Gradient accumulation**: For larger batch sizes on limited hardware
2. **Mixed precision training**: Using FP16 to reduce memory usage and speed up training
3. **Learning rate scheduling**: Gradual warmup followed by decay
4. **Class weighting**: For datasets with class imbalance

### 7.4 Memory Considerations

- SegFormer is generally memory-efficient compared to other transformer-based segmentation models
- For high-resolution images, consider:
  - Training with smaller crops
  - Using gradient checkpointing
  - Implementing efficient attention mechanisms

Sources: [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb]()

## 8. Conclusion

SegFormer offers an efficient and effective approach to semantic segmentation by combining hierarchical transformer encoders with a lightweight MLP decoder. Its design eliminates the need for positional encoding and complex decoding mechanisms while achieving competitive performance.

The Hugging Face Transformers implementation makes it accessible to fine-tune SegFormer on custom datasets, enabling its application to various semantic segmentation tasks. By following the fine-tuning pipeline and best practices outlined in this documentation, you can leverage SegFormer for your specific use cases.

For comparison with other segmentation approaches in the Transformers-Tutorials repository, see [MaskFormer for Segmentation Tasks](#5.2).

Sources: [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb]()

---

# Page: MaskFormer for Segmentation Tasks

# MaskFormer for Segmentation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MaskFormer/README.md](MaskFormer/README.md)
- [SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb](SegFormer/Fine_tune_SegFormer_on_custom_dataset.ipynb)

</details>



## Purpose and Scope

This document provides a technical overview of MaskFormer, a transformer-based model for image segmentation tasks. MaskFormer introduces a universal approach that can handle semantic, instance, and panoptic segmentation under a single unified framework. This page covers its architecture, capabilities across different segmentation paradigms, and usage patterns within the Transformers-Tutorials repository. For related information about SegFormer, another segmentation architecture in this repository, see [SegFormer for Image Segmentation](#5.1).

Sources: `MaskFormer/README.md`

## Architecture Overview

MaskFormer adopts a mask classification paradigm rather than the traditional pixel classification approach for segmentation tasks. This fundamental shift allows it to handle all segmentation types with a single architecture.

### MaskFormer Architecture

```mermaid
graph TD
    I["Input Image"] --> B["Pixel Backbone\n(ResNet/Swin Transformer)"]
    B --> PE["Pixel Embeddings"]
    B --> TE["Transformer Encoder"]
    TE --> TD["Transformer Decoder"]
    TD --> QE["Query Embeddings (N)"]
    
    subgraph "Mask Classification"
        QE --> MP["Mask Prediction Module"]
        PE --> MP
        QE --> CP["Class Prediction Module"]
        MP --> BM["Binary Masks (N)"]
        CP --> CL["Class Labels (N)"]
        BM --> FS["Final Segmentation"]
        CL --> FS
    end
```

The key components include:

- **Pixel Backbone**: Extracts rich visual features from the input image (typically ResNet or Swin Transformer)
- **Transformer Encoder-Decoder**: Processes image features and generates N query embeddings
- **Mask Prediction Module**: Creates binary masks from the interaction between query embeddings and pixel embeddings
- **Class Prediction Module**: Assigns a semantic class to each mask
- **Final Segmentation**: Combines masks and class predictions to produce the final output according to the specific segmentation task

Sources: `MaskFormer/README.md`

## Segmentation Tasks

MaskFormer unifies three distinct segmentation paradigms through its mask classification approach:

### Types of Segmentation Tasks

```mermaid
graph TD
    subgraph "Input Image"
        I["Original Image"]
    end
    
    subgraph "Segmentation Types"
        I --> S["Semantic Segmentation"]
        I --> IN["Instance Segmentation"]
        I --> P["Panoptic Segmentation"]
    end
    
    subgraph "Outputs"
        S --> SO["Class per pixel\n(What is where)"]
        IN --> INO["Instances with masks\n(Which object is where)"]
        P --> PO["Complete scene parsing\n(Both stuff and things)"]
    end
    
    subgraph "MaskFormer Unified Approach"
        SO --> MF["MaskFormer"]
        INO --> MF
        PO --> MF
    end
```

### Semantic Segmentation

Semantic segmentation assigns a class label to each pixel in an image, treating all instances of the same class as a single entity. MaskFormer approaches this by predicting N masks and their corresponding class labels, then combining these for the final pixel-wise classification.

### Instance Segmentation

Instance segmentation detects and segments individual object instances, distinguishing between multiple objects of the same class. MaskFormer's query-based approach naturally handles instance-level distinctions by assigning different masks to different object instances.

### Panoptic Segmentation

Panoptic segmentation provides a comprehensive scene understanding by combining semantic segmentation for "stuff" classes (amorphous regions like sky, road) and instance segmentation for "things" classes (countable objects). MaskFormer seamlessly handles this unified task through its mask classification framework.

Sources: `MaskFormer/README.md`

## Using MaskFormer for Inference

The Transformers library provides pre-trained MaskFormer models for each segmentation task. The inference workflow follows a consistent pattern regardless of the task:

### Inference Pipeline

```mermaid
flowchart LR
    M["MaskFormerForSegmentation.from_pretrained()"] --> P["MaskFormerImageProcessor.from_pretrained()"]
    P --> I["Load Input Image"]
    I --> PR["Preprocess Image\nwith processor"]
    PR --> F["Forward Pass\nwith model.forward()"]
    F --> PP["Postprocess Outputs\nwith processor methods"]
    PP --> V["Visualization or Further Processing"]
```

Key classes for inference:

- `MaskFormerForSegmentation`: Model for all segmentation types, configured based on the pre-trained weights
- `MaskFormerImageProcessor`: Handles preprocessing of images and postprocessing of model outputs

The inference process varies slightly based on the segmentation task:

| Segmentation Type | Post-processing Method |
|-------------------|------------------------|
| Semantic | `processor.post_process_semantic_segmentation()` |
| Instance | `processor.post_process_instance_segmentation()` |
| Panoptic | `processor.post_process_panoptic_segmentation()` |

Sources: `MaskFormer/README.md`

## Fine-tuning MaskFormer on Custom Data

The repository includes tutorials for fine-tuning MaskFormer on custom datasets for all three segmentation tasks. The general workflow remains consistent while task-specific components are adapted.

### Fine-tuning Workflow

```mermaid
flowchart TD
    CD["Custom Dataset"] --> DP["Data Preprocessing"]
    DP --> DL["DataLoader Creation"]
    
    PM["Pre-trained MaskFormerForSegmentation"] --> MC["Model Configuration\n(Task-specific settings)"]
    
    DL --> TL["Training Loop"]
    MC --> TL
    TL --> EV["Evaluation\n(Task-specific metrics)"]
    EV -- "Loop until convergence" --> TL
    EV -- "Final model" --> FM["Fine-tuned MaskFormer"]
```

### Task-Specific Fine-tuning Components

Each segmentation task requires specific considerations during fine-tuning:

| Task | Dataset Format | Loss Function | Evaluation Metrics |
|------|----------------|---------------|-------------------|
| Semantic | Pixel-level class annotations | Cross-entropy | mIoU, Pixel Accuracy |
| Instance | Object masks with class and instance IDs | Dice/F1 + Classification | mAP, AP50, AP75 |
| Panoptic | Combined "stuff" and "things" annotations | Combined semantic and instance losses | PQ (Panoptic Quality) |

Sources: `MaskFormer/README.md`

## Data Preparation for MaskFormer

Proper data preparation is crucial for successful fine-tuning:

```mermaid
flowchart TD
    I["Input Images"] --> A["Annotations"]
    
    subgraph "Preprocessing"
        A --> SD["Semantic Datasets\n(Class per pixel)"]
        A --> ID["Instance Datasets\n(Masks per object)"]
        A --> PD["Panoptic Datasets\n(Stuff + Things masks)"]
    end
    
    subgraph "Transformations"
        SD & ID & PD --> RS["Resize"]
        RS --> NM["Normalize"]
        NM --> AG["Augmentation\n(Optional)"]
    end
    
    AG --> DL["DataLoader"]
    DL --> MF["MaskFormer Training"]
```

Key considerations for data preparation:

1. **Format compatibility**: Ensure annotations match the target task format
2. **Preprocessing**: Apply consistent transformations for both training and evaluation
3. **Batch creation**: Properly collate images and masks for efficient training

Sources: `MaskFormer/README.md`

## Integration with Hugging Face Ecosystem

MaskFormer is fully integrated with the Hugging Face Transformers library, leveraging its tools and workflows:

```mermaid
graph TD
    T["transformers"] --> M["MaskFormerForSegmentation"]
    T --> P["MaskFormerImageProcessor"]
    T --> C["MaskFormerConfig"]
    
    M --> PT["Pre-trained Models\non Hugging Face Hub"]
    PT --> SM["Semantic Models\n(facebook/maskformer-swin-base-ade)"]
    PT --> PM["Panoptic Models\n(facebook/maskformer-swin-large-coco)"]
    
    P --> IP["Input Processing"]
    P --> OP["Output Processing"]
    
    M & P & C --> TR["Transformers Trainer API"]
    TR --> FT["Fine-tuning Workflows"]
```

The key integration points include:

- Pre-trained models available on the Hugging Face Hub
- Seamless integration with the Transformers API for loading and using models
- Compatibility with training utilities like the Trainer API
- Processing tools specifically designed for segmentation tasks

Sources: `MaskFormer/README.md`

## Conclusion

MaskFormer represents a significant advancement in segmentation model architecture by unifying different segmentation paradigms under a mask classification approach. The Transformers-Tutorials repository provides comprehensive examples of how to leverage MaskFormer for both inference and fine-tuning across semantic, instance, and panoptic segmentation tasks.

When selecting between segmentation models in this repository, consider that MaskFormer excels at handling multiple segmentation types with a single architecture, while task-specific models like SegFormer may offer optimized performance for particular applications.

Sources: `MaskFormer/README.md`

---

# Page: Document AI Models and Tasks

# Document AI Models and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb](LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb)
- [LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb](LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb)
- [README.md](README.md)

</details>



This page provides an overview of Document AI models and tasks available in the Transformers-Tutorials repository. Document AI refers to AI systems designed to understand, analyze, and extract information from document images, including text, layout, tables, and other visual elements. These models extend beyond simple OCR to understand document structure and semantic relationships between elements.

For text-only NLP tasks like question answering or text classification, see [NLP Models and Tasks](#4). For vision-related tasks that don't involve document understanding, see [Vision Models and Tasks](#5).

## Document AI Model Architectures

The repository contains tutorials for several document understanding model families that combine text, layout, and visual information in different ways:

```mermaid
flowchart TD
    subgraph "Document AI Model Families"
        LayoutLM["LayoutLM Family Models"] --> LayoutLMv1["LayoutLM"]
        LayoutLM --> LayoutLMv2["LayoutLMv2"]
        LayoutLM --> LayoutLMv3["LayoutLMv3"]
        LayoutLM --> LayoutXLM["LayoutXLM"]
        
        TabularModels["Tabular Understanding Models"] --> TAPAS["TAPAS"]
        TabularModels --> TableTr["Table Transformer"]
        
        DocumentEncoders["Document Encoder-Decoders"] --> Donut["Donut"]
        DocumentEncoders --> TrOCR["TrOCR"]
        
        HTMLModels["HTML/Markup Models"] --> MarkupLM["MarkupLM"]
        
        OtherDocModels["Other Document Models"] --> DiT["DiT"]
    end
    
    LayoutLMv1 --> layoutlmText["Text + Layout"]
    LayoutLMv2 --> layoutlmv2Text["Text + Layout + Vision"]
    LayoutLMv3 --> layoutlmv3Text["Text + Layout + Vision (Unified)"]
    LayoutXLM --> layoutxlmText["Text + Layout + Vision (Multilingual)"]
    
    TAPAS --> tapasProps["Table Structure + Text"]
    Donut --> donutProps["Vision to Text Generation"]
    TrOCR --> trocrProps["Vision to Text for OCR"]
    MarkupLM --> markupProps["HTML/XML Structure + Text"]
```

Sources: [README.md:63-81]()

## Key Document Understanding Tasks

The repository demonstrates how to use transformer models for various document understanding tasks:

```mermaid
flowchart LR
    subgraph "Document AI Tasks"
        docclass["Document Classification"]
        tokclass["Form Understanding/Token Classification"]
        docqa["Document QA"]
        tableqa["Table Question Answering"]
        factverif["Table Fact Verification"]
        docparse["Document Parsing/Information Extraction"]
        ocr["Optical Character Recognition"]
        webpage["Web Page Understanding"]
    end
    
    subgraph "Model Implementations"
        layoutlm["LayoutLMForSequenceClassification"]
        layoutlmtoken["LayoutLMForTokenClassification"]
        layoutlmv2seq["LayoutLMv2ForSequenceClassification"]
        layoutlmv2token["LayoutLMv2ForTokenClassification"]
        layoutlmv2qa["LayoutLMv2ForQuestionAnswering"]
        layoutlmv3["LayoutLMv3ForTokenClassification"]
        layoutxlm["LayoutXLMForTokenClassification"]
        tapasqa["TapasForQuestionAnswering"]
        tapasclass["TapasForSequenceClassification"]
        donutgen["DonutProcessor + VisionEncoderDecoder"]
        trocr["TrOCRProcessor + VisionEncoderDecoder"]
        markuplm["MarkupLMForQuestionAnswering"]
    end
    
    docclass --> layoutlm & layoutlmv2seq
    tokclass --> layoutlmtoken & layoutlmv2token & layoutlmv3 & layoutxlm
    docqa --> layoutlmv2qa
    tableqa --> tapasqa
    factverif --> tapasclass
    docparse --> donutgen
    ocr --> trocr
    webpage --> markuplm
```

Sources: [README.md:63-81](), [README.md:105-114]()

## Document AI Model Capabilities

The Document AI models in the repository differ in their capabilities and modalities they can process:

| Model | Text | Layout | Visual | Language Support | Key Use Cases |
|-------|------|--------|--------|-----------------|---------------|
| LayoutLM | ✓ | ✓ | ✗ | English | Document classification, form understanding |
| LayoutLMv2 | ✓ | ✓ | ✓ | English | Document classification, form understanding, DocVQA |
| LayoutLMv3 | ✓ | ✓ | ✓ | English | Form understanding with better visual features |
| LayoutXLM | ✓ | ✓ | ✓ | Multilingual | Cross-lingual document understanding |
| TAPAS | ✓ | Table structure | ✗ | English | Table QA, fact verification |
| Donut | ✓ | ✓ | ✓ | Multilingual | Document parsing, DocVQA, document classification |
| TrOCR | ✓ | ✗ | ✓ | Various | Optical character recognition |
| MarkupLM | ✓ | HTML/XML structure | ✗ | English | Web page understanding |

Sources: [README.md:63-82]()

## Document Data Processing Pipeline

Document AI models require specialized preprocessing to handle the multimodal nature of document data:

```mermaid
flowchart TD
    doc["Document Image"] --> ocr["OCR Engine (e.g., Tesseract)"]
    doc --> imgproc["Image Preprocessing"]
    
    ocr --> words["OCR Output (words + bounding boxes)"]
    words --> normalize["Text Normalization"]
    words --> layoutfeats["Layout Features Extraction"]
    
    imgproc --> resize["Resize/Normalize Image"]
    resize --> visual["Visual Features"]
    
    normalize --> tokens["Tokenization"]
    layoutfeats --> bbox["Normalized Bounding Boxes"]
    
    tokens --> input_ids["input_ids"]
    tokens --> attention_mask["attention_mask"]
    tokens --> token_type_ids["token_type_ids"]
    bbox --> bbox_inputs["bbox coordinates"]
    visual --> pixel_values["pixel_values"]
    
    subgraph "Model Input Tensors"
        input_ids
        attention_mask  
        token_type_ids
        bbox_inputs
        pixel_values
    end
    
    subgraph "Document Processors"
        processor["DocumentProcessor 
        (e.g., LayoutLMv2Processor)"]
    end
    
    doc --> processor
    processor --> input_ids & attention_mask & token_type_ids & bbox_inputs & pixel_values
```

Sources: [README.md:171-235]()

## LayoutLM Family Models

The LayoutLM family represents the core document understanding models in the repository, incorporating textual, layout, and visual features:

### Model Evolution

```mermaid
flowchart LR
    layoutlm["LayoutLM (v1)"] --> layoutlmv2["LayoutLMv2"]
    layoutlmv2 --> layoutlmv3["LayoutLMv3"]
    layoutlmv2 --> layoutxlm["LayoutXLM"]
    
    subgraph "Feature Incorporation"
        direction TB
        textf["Text Features"]
        layoutf["Layout Features"]
        visualf["Visual Features"]
    end
    
    layoutlm --- textf & layoutf
    layoutlmv2 --- textf & layoutf & visualf
    layoutlmv3 --- textf & layoutf & visualf
    layoutxlm --- textf & layoutf & visualf
```

### Example Tasks

1. **Document Classification (RVL-CDIP)**
   - Task: Classify document images into categories (e.g., letter, form, invoice)
   - Model: `LayoutLMv2ForSequenceClassification`
   - Dataset: RVL-CDIP (16k document images across categories)

2. **Form Understanding (FUNSD)**
   - Task: Extract and classify form elements (question, answer, header, other)
   - Model: `LayoutLMv2ForTokenClassification`
   - Dataset: FUNSD (annotated form images with labeled fields)

3. **Document Visual Question Answering (DocVQA)**
   - Task: Answer questions about document content
   - Model: `LayoutLMv2ForQuestionAnswering`
   - Dataset: DocVQA (questions and answers about document images)

Sources: [LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb](), [LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb](), [README.md:63-76]()

## Table Understanding Models

The repository includes models specialized for understanding tabular data in documents:

### TAPAS

TAPAS is a table-based model that extends BERT with:
- Table structure awareness
- Table cell selection mechanisms
- Aggregate operations for numerical reasoning

Supported tasks:
1. **Table Question Answering (SQA)**
   - Example: "What was the total score for the home team?"
   - Model: `TapasForQuestionAnswering`

2. **Table Fact Verification (TabFact)**
   - Task: Determine if a statement about a table is true/false
   - Model: `TapasForSequenceClassification`

### Table Transformer

A model for detecting tables in documents and recognizing their structure:
- Table detection: Locating tables in document images
- Table structure recognition: Identifying rows, columns, and cells

Sources: [README.md:105-109]()

## Document Visual Question Answering and Parsing

Several models in the repository support extracting structured information from documents:

### Donut

Donut uses an encoder-decoder architecture:
- Vision encoder: Processes document images
- Text decoder: Generates structured output (JSON/XML)

Supported tasks:
1. **Document Classification**
   - Generate document type classification
   
2. **Document Parsing (CORD)**
   - Extract structured information from receipts/invoices
   
3. **Document Visual Question Answering**
   - Answer questions about document content

### TrOCR

TrOCR is specialized for optical character recognition:
- Vision Transformer encoder
- Text Transformer decoder
- Handles printed and handwritten text

Sources: [README.md:43-47](), [README.md:110-114]()

## Fine-tuning Process for Document AI Models

The repository demonstrates the fine-tuning process for document AI models following this general workflow:

```mermaid
flowchart LR
    subgraph "Document AI Fine-tuning Pipeline"
        data["Dataset Preparation"] --> proc["Document Processing"]
        proc --> dataloaders["Dataset & DataLoaders"]
        dataloaders --> model["Initialize Pre-trained Model"]
        model --> train["Training Loop"]
        train --> eval["Evaluation"]
    end
    
    subgraph "Key Components"
        direction TB
        processor["DocumentProcessor
        (e.g., LayoutLMv2Processor)"]
        
        modelsub["Document Models
        (e.g., LayoutLMv2ForTokenClassification)"]
        
        training["Training Methods
        - Native PyTorch
        - HuggingFace Trainer
        - PyTorch Lightning"]
    end
    
    proc --- processor
    model --- modelsub
    train --- training
```

### Data Processing for Document AI

Document AI models require specialized preprocessing to handle:
1. Text tokenization
2. Layout/positional information normalization
3. Image preprocessing

The repository uses document processors (e.g., `LayoutLMv2Processor`) that combine:
- A tokenizer for text
- A feature extractor for images
- Bounding box normalization

Example of preparing inputs:

```python
# Document processors handle text, layout, and images
processor = LayoutLMv2Processor.from_pretrained("microsoft/layoutlmv2-base-uncased")

# Process document image with OCR text and bounding boxes
encoding = processor(
    image=image,
    words=words,
    boxes=boxes,
    truncation=True,
    padding="max_length",
    max_length=512,
    return_tensors="pt"
)

# Encoding contains all required model inputs
inputs = {
    "input_ids": encoding.input_ids,
    "attention_mask": encoding.attention_mask,
    "token_type_ids": encoding.token_type_ids,
    "bbox": encoding.bbox,
    "pixel_values": encoding.pixel_values,
}
```

Sources: [README.md:171-235]()

## Practical Considerations

### Datasets

Common document understanding datasets used in the tutorials:
- **RVL-CDIP**: Document classification (16 classes)
- **FUNSD**: Form understanding with labeled semantic entities
- **CORD**: Receipt parsing with hierarchical field extraction
- **DocVQA**: Question answering on document images
- **SQA/TabFact**: Table question answering and fact verification

### Training Approaches

The repository demonstrates different training frameworks:
1. **Native PyTorch**: Full control over training loop
2. **HuggingFace Trainer**: Simplified training API
3. **PyTorch Lightning**: Structured, scalable training

### Performance Optimization

Key considerations for document AI models:
- Memory usage (document images require significant memory)
- Batch size limitations (often smaller than text-only models)
- Input truncation strategies (documents can be very long)
- Preprocessing efficiency (OCR can be a bottleneck)

Sources: [README.md:246-300]()

## Integration with Hugging Face Ecosystem

The document AI models integrate with the wider Hugging Face ecosystem:

```mermaid
flowchart TD
    subgraph "HuggingFace Components"
        trans["🤗 Transformers"]
        datasets["🤗 Datasets"]
        tok["🤗 Tokenizers"]
        accel["🤗 Accelerate"]
        hub["🤗 Model Hub"]
    end
    
    subgraph "Document AI Components"
        docmodels["Document AI Models
        - LayoutLM Family
        - TAPAS
        - Donut
        - TrOCR"]
        
        processors["Document Processors
        - LayoutLMProcessor
        - LayoutLMv2Processor
        - DonutProcessor
        - TrOCRProcessor"]
        
        pipelines["Document Pipelines
        - DocumentQuestionAnswering
        - TableQuestionAnswering
        - ImageToText"]
    end
    
    trans --> docmodels & processors & pipelines
    datasets --> docdata["Document Datasets"]
    tok --> processors
    docmodels --> hub
    accel --> doctrain["Document Model Training"]
```

Sources: [README.md:3-9](), [README.md:142-167]()

## Summary

Document AI models in the Transformers-Tutorials repository demonstrate how to leverage transformer architectures for understanding documents that contain text, layout, and visual elements. These models extend traditional NLP to incorporate spatial and visual information essential for document understanding tasks.

The tutorials provide practical examples of fine-tuning and using these models for tasks including document classification, form understanding, document QA, table understanding, and document parsing. The implementation approaches follow common patterns seen throughout the repository, with special consideration for the multimodal nature of document data.

---

# Page: LayoutLM Models for Document Understanding

# LayoutLM Models for Document Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LayoutLM/Fine_tuning_LayoutLMForTokenClassification_on_FUNSD.ipynb](LayoutLM/Fine_tuning_LayoutLMForTokenClassification_on_FUNSD.ipynb)
- [LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb](LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb)
- [LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb](LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb)

</details>



## Purpose and Scope

This document explains how to use the LayoutLM family of models for document understanding tasks within the Transformers-Tutorials repository. LayoutLM models are multimodal transformer architectures designed to understand both the textual content and the spatial layout of document images. This page focuses on the implementation, usage patterns, and fine-tuning procedures for LayoutLM models on document classification and information extraction tasks.

## LayoutLM Model Family Overview

LayoutLM models extend traditional language models by incorporating spatial layout information of text, making them particularly effective for document understanding tasks where the relative position of text elements matters.

```mermaid
flowchart TD
    subgraph "LayoutLM Family Architecture"
        direction TB
        input["Document Input"] --> proc["Document Processing"]
        proc --> features["Feature Extraction"]
        
        subgraph "Features"
            direction LR
            text["Text Tokens"] 
            layout["Layout Information"]
            visual["Visual Features"]
        end
        
        features --> text
        features --> layout
        features -.-> visual

        text --> embed["Feature Embedding"]
        layout --> embed
        visual -.-> embed
        
        embed --> encoder["Transformer Encoder"]
        encoder --> tasks["Downstream Tasks"]
    end
    
    subgraph "Model Versions"
        direction TB
        v1["LayoutLM (v1)"]
        v2["LayoutLMv2"]
    end
    
    v1 --- text
    v1 --- layout
    v2 --- text
    v2 --- layout
    v2 --- visual
    
    subgraph "Downstream Applications"
        direction TB
        doc_class["Document Classification"]
        token_class["Token Classification"]
    end
    
    tasks --> doc_class
    tasks --> token_class
```

Sources: `LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb`, `LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb`, `LayoutLM/Fine_tuning_LayoutLMForTokenClassification_on_FUNSD.ipynb`

## Model Versions and Capabilities

The repository showcases two main versions of LayoutLM:

| Model Version | Key Features | Visual Features | Supported Tasks |
|---------------|-------------|----------------|-----------------|
| LayoutLM (v1) | Text tokens + 2D position embeddings | No | Document classification, Token classification |
| LayoutLMv2    | Text tokens + 2D position embeddings + Visual features | Yes (ResNet) | Document classification, Token classification |

Each version builds upon the previous one, with LayoutLMv2 incorporating visual features to enhance document understanding capabilities.

```mermaid
graph TD
    subgraph "Model to Code Entity Mapping"
        doc["Document Understanding"] --> layoutLMFamily["LayoutLM Model Family"]
        
        layoutLMFamily --> v1Implementation["LayoutLMModel"]
        layoutLMFamily --> v2Implementation["LayoutLMv2Model"]
        
        v1Implementation --> v1SeqClass["LayoutLMForSequenceClassification"]
        v1Implementation --> v1TokenClass["LayoutLMForTokenClassification"]
        
        v2Implementation --> v2SeqClass["LayoutLMv2ForSequenceClassification"]
        v2Implementation --> v2TokenClass["LayoutLMv2ForTokenClassification"]
        
        subgraph "Processors"
            v1Proc["LayoutLMProcessor"]
            v2Proc["LayoutLMv2Processor"]
        end
        
        v1Implementation --- v1Proc
        v2Implementation --- v2Proc
    end
```

Sources: `LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb`, `LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb`

## Core Components

### Model Classes

The repository utilizes Hugging Face's implementations of LayoutLM models:

1. **Base Models**:
   - `LayoutLMModel`: The base LayoutLM model
   - `LayoutLMv2Model`: The enhanced version with visual feature integration

2. **Task-Specific Models**:
   - `LayoutLMForSequenceClassification`: For document classification tasks
   - `LayoutLMForTokenClassification`: For token-level tasks (e.g., form field recognition)
   - `LayoutLMv2ForSequenceClassification`: V2 model for document classification
   - `LayoutLMv2ForTokenClassification`: V2 model for token-level tasks

### Processors

The processors handle the preparation of inputs for the models:

1. `LayoutLMProcessor`: Combines a tokenizer and a feature extractor
2. `LayoutLMv2Processor`: Combines a tokenizer, feature extractor, and image processor

## Document Tasks

### Document Classification

Document classification involves categorizing entire document images into predefined classes. The tutorial demonstrates fine-tuning LayoutLMv2 on the RVL-CDIP dataset.

```mermaid
flowchart LR
    subgraph "Document Classification Pipeline"
        input["Document Image"] --> preprocess["Preprocessing"]
        preprocess --> features["Feature Extraction"]
        features --> model["LayoutLMv2ForSequenceClassification"]
        model --> output["Document Category"]
    end
    
    subgraph "RVL-CDIP Classes"
        direction TB
        classes["16 Document Categories:
        letter, form, email, handwritten,
        advertisement, scientific report,
        scientific publication, specification,
        file folder, news article, budget,
        invoice, presentation, questionnaire,
        resume, memo"]
    end
    
    output --> classes
```

Sources: `LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb`

### Token Classification

Token classification for documents involves labeling each token with a specific semantic entity type. The repository demonstrates fine-tuning LayoutLM and LayoutLMv2 on the FUNSD dataset for form understanding.

```mermaid
flowchart LR
    subgraph "Token Classification Pipeline"
        input["Form Image"] --> ocr["OCR Processing"]
        ocr --> tokenize["Tokenization"]
        tokenize --> bbox["Bounding Box Extraction"]
        bbox --> model["LayoutLMv2ForTokenClassification"]
        model --> output["Token Labels"]
    end
    
    subgraph "FUNSD Entity Types"
        direction TB
        entities["Entity Types:
        QUESTION
        ANSWER
        HEADER
        OTHER"]
    end
    
    output --> entities
```

Sources: `LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb`, `LayoutLM/Fine_tuning_LayoutLMForTokenClassification_on_FUNSD.ipynb`

## Implementation Details

### Input Preprocessing

Both models require careful preprocessing of document images:

1. **Text Extraction**: OCR is performed to extract text and bounding boxes
2. **Normalization**: Bounding box coordinates are normalized
3. **Tokenization**: Text is tokenized and aligned with bounding boxes
4. **Image Processing**: For LayoutLMv2, images are processed for visual feature extraction

### Fine-tuning Process

The general fine-tuning workflow follows these steps:

```mermaid
flowchart TB
    subgraph "LayoutLM Fine-tuning Workflow"
        direction TB
        dataset["Load Dataset"] --> preprocess["Preprocess Documents"]
        preprocess --> tokenize["Tokenize Text + Extract Layout"]
        tokenize --> dataloaders["Create DataLoaders"]
        dataloaders --> model["Initialize Model"]
        model --> train["Fine-tune Model"]
        train --> evaluate["Evaluate Performance"]
        evaluate --> save["Save Fine-tuned Model"]
    end
```

Sources: `LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb`, `LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb`

## Datasets Used

### RVL-CDIP

Used for document classification, the RVL-CDIP (Ryerson Vision Lab Complex Document Information Processing) dataset contains 400,000 grayscale images in 16 classes.

### FUNSD

Used for token classification, the FUNSD (Form Understanding in Noisy Scanned Documents) dataset contains annotated form images with labeled semantic entities.

## Code Examples

### Document Classification Example

The key steps for document classification with LayoutLMv2:

1. **Initialize Processor and Model**:
   ```python
   processor = LayoutLMv2Processor.from_pretrained("microsoft/layoutlmv2-base-uncased")
   model = LayoutLMv2ForSequenceClassification.from_pretrained("microsoft/layoutlmv2-base-uncased", num_labels=16)
   ```

2. **Preprocess Documents**:
   ```python
   def preprocess_data(examples):
       # Process images
       images = [Image.open(path).convert("RGB") for path in examples["image_path"]]
       # Apply OCR if needed
       # Process with processor
       encoded_inputs = processor(images, padding="max_length", truncation=True)
       encoded_inputs["labels"] = examples["label"]
       return encoded_inputs
   ```

3. **Fine-tune and Evaluate**:
   ```python
   trainer = Trainer(
       model=model,
       args=training_args,
       train_dataset=train_dataset,
       eval_dataset=val_dataset,
       compute_metrics=compute_metrics
   )
   trainer.train()
   ```

Sources: `LayoutLMv2/RVL-CDIP/Fine_tuning_LayoutLMv2ForSequenceClassification_on_RVL_CDIP.ipynb`

### Token Classification Example

The key steps for token classification with LayoutLMv2:

1. **Initialize Processor and Model**:
   ```python
   processor = LayoutLMv2Processor.from_pretrained("microsoft/layoutlmv2-base-uncased")
   model = LayoutLMv2ForTokenClassification.from_pretrained("microsoft/layoutlmv2-base-uncased", num_labels=len(labels))
   ```

2. **Preprocess Documents**:
   ```python
   def preprocess_data(examples):
       images = [Image.open(path).convert("RGB") for path in examples["image_path"]]
       words = examples["words"]
       boxes = examples["bboxes"]
       word_labels = examples["labels"]
       
       encoded_inputs = processor(
           images, 
           words,
           boxes=boxes,
           word_labels=word_labels,
           padding="max_length",
           truncation=True
       )
       return encoded_inputs
   ```

3. **Fine-tune and Evaluate**:
   ```python
   trainer = Trainer(
       model=model,
       args=training_args,
       train_dataset=train_dataset,
       eval_dataset=test_dataset,
       data_collator=data_collator,
       compute_metrics=compute_metrics,
   )
   trainer.train()
   ```

Sources: `LayoutLMv2/FUNSD/Fine_tuning_LayoutLMv2ForTokenClassification_on_FUNSD.ipynb`

## Practical Considerations

### Performance and Resource Requirements

LayoutLM models, especially LayoutLMv2, are resource-intensive due to:
- Processing high-resolution document images
- Handling both text and visual features
- Large model size (LayoutLMv2-base has ~200M parameters)

The tutorials are designed to run on GPU-enabled environments, with typical fine-tuning requiring at least 12GB of GPU memory.

### OCR Integration

The tutorials assume OCR has been applied to extract text and bounding boxes. For the FUNSD dataset, this information is provided in the annotations. For custom applications, you would need to integrate an OCR solution like Tesseract or a commercial OCR API.

## Conclusion

LayoutLM models provide a powerful framework for document understanding tasks by combining textual content with spatial layout and visual information. The tutorials in the repository demonstrate how to effectively fine-tune these models for document classification and token classification tasks, providing a foundation for building document AI applications.

---

# Page: Multimodal Models and Tasks

# Multimodal Models and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InstructBLIP/.DS_Store](InstructBLIP/.DS_Store)
- [InstructBLIP/Inference_with_InstructBLIP.ipynb](InstructBLIP/Inference_with_InstructBLIP.ipynb)
- [README.md](README.md)
- [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb](VideoLLaVa/Fine_tune_Video_LLaVa.ipynb)
- [VideoLLaVa/Inference_with_Video_LLaVa.ipynb](VideoLLaVa/Inference_with_Video_LLaVa.ipynb)

</details>



This page provides an overview of multimodal models and tasks covered in the Transformers-Tutorials repository. Multimodal models combine multiple types of data inputs (such as text, images, video, and audio) to perform tasks that require understanding across different modalities. This page focuses specifically on vision-language models that bridge the gap between visual understanding and natural language processing.

## Introduction to Multimodal Models

Multimodal models are designed to process and understand information from multiple data types simultaneously. In the context of this repository, these models typically combine visual input (images or videos) with textual understanding, enabling AI systems to answer questions about visual content, describe images, and reason about visual scenes using natural language.

```mermaid
flowchart TD
    subgraph "Multimodal Models"
        A["Input Processing"] --> B["Visual Encoder"]
        A --> C["Text Encoder"]
        B --> D["Cross-Modal Integration"]
        C --> D
        D --> E["Output Generation"]
    end
    
    subgraph "Input Types"
        I1["Text/Prompts"] --> A
        I2["Images"] --> A
        I3["Videos"] --> A
    end
    
    subgraph "Output Types"
        E --> O1["Text Responses"]
        E --> O2["Visual References"]
        E --> O3["Multimodal Understanding"]
    end
```

Sources: 
- [README.md:10-138]()
- [InstructBLIP/Inference_with_InstructBLIP.ipynb:8-15]()
- [VideoLLaVa/Inference_with_Video_LLaVa.ipynb:18-30]()

## Key Multimodal Models in the Repository

The repository covers several important multimodal models that demonstrate different approaches to combining vision and language understanding:

### VideoLLaVa

VideoLLaVa is a Large Vision-Language Model that can process both images and videos as input. It leverages a universal visual encoder to handle both modalities seamlessly, allowing for multimodal conversations.

Key features:
- Accepts both images and videos as input in an interleaved manner
- Uses a unified visual representation for both modalities
- Can answer questions about videos, including temporal aspects and action prediction
- Supports conversation-style interactions

```mermaid
flowchart LR
    V["Video Input"] --> VF["Frame Sampling\n(8 frames)"]
    I["Image Input"] --> IE["Visual Encoder"]
    VF --> IE
    P["Text Prompt"] --> TE["Text Encoder"]
    IE --> CM["Cross-Modal\nFusion"]
    TE --> CM
    CM --> LLM["Large Language\nModel"]
    LLM --> O["Generated\nResponse"]
```

Sources:
- [VideoLLaVa/Inference_with_Video_LLaVa.ipynb:18-30]()
- [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:45-57]()

### InstructBLIP

InstructBLIP is a vision-language instruction-tuned version of BLIP-2, designed to enable chat conversations about images. It connects visual inputs to large language models for complex reasoning and understanding.

Key features:
- Allows conversation-style interaction about images
- Uses either Vicuna (LLaMA) or Flan-T5 as its language model backend
- Supports a variety of instruction-following visual reasoning tasks
- Capable of handling complex questions about visual content

```mermaid
flowchart LR
    I["Image Input"] --> VE["Vision\nEncoder"]
    P["User Prompt\n(with <image> token)"] --> TP["Text\nProcessor"]
    VE --> QF["Query Feature\nExtraction"]
    TP --> D["Language Model\nDecoder"]
    QF --> D
    D --> R["Response\nGeneration"]
```

Sources:
- [InstructBLIP/Inference_with_InstructBLIP.ipynb:8-46]()
- [README.md:49-51]()

### ViLT

ViLT (Vision-and-Language Transformer) is a multimodal model that minimizes the computational overhead for vision-language tasks by directly feeding visual embeddings into a transformer architecture.

Key features:
- Performs visual question answering (VQA)
- Supports image-text retrieval
- Enables natural language visual reasoning (NLVR)
- Provides masked language modeling capabilities with visual context

Sources:
- [README.md:119-124]()

## Common Multimodal Tasks

The multimodal models in this repository are designed to tackle various tasks that require understanding both visual and textual information:

```mermaid
graph TD
    MM["Multimodal Models"] --> VQA["Visual Question\nAnswering"]
    MM --> CAP["Image/Video\nCaptioning"]
    MM --> RET["Image-Text\nRetrieval"]
    MM --> NLVR["Natural Language\nVisual Reasoning"]
    MM --> ACT["Action Prediction/\nTemporal Understanding"]
    
    subgraph "Task Examples"
        VQA --- Q1["What is the person\ndoing in this image?"]
        CAP --- Q2["Generate a detailed\ndescription of this video"]
        RET --- Q3["Find the image that\nmatches this text"]
        NLVR --- Q4["Are there two people\nwearing hats?"]
        ACT --- Q5["What will happen next\nin this video?"]
    end
```

### Visual Question Answering (VQA)

VQA tasks involve answering natural language questions about images or videos. The model must understand both the visual content and the question to generate an accurate answer.

Examples:
- Answering "What color is the car?" based on an image
- Determining "How many people are in the scene?"
- Explaining "Why is this video funny?"

Sources:
- [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:45-57]()
- [README.md:121]()

### Image/Video Captioning

These tasks require generating textual descriptions of visual content. The model must identify objects, actions, and relationships within the visual medium and express them in natural language.

Examples:
- Generating a detailed description of an image
- Summarizing the main actions in a video
- Creating explanatory captions for complex scenes

Sources:
- [README.md:49-51]()

### Image-Text Retrieval

This task involves matching images with related text descriptions or vice versa. The model must understand cross-modal relationships to identify the best matches.

Examples:
- Finding images that match a given text description
- Retrieving the most relevant text for a given image
- Ranking a set of images based on their relevance to a text query

Sources:
- [README.md:123]()

### Natural Language Visual Reasoning (NLVR)

NLVR tasks require the model to reason about visual content to determine the validity of natural language statements.

Examples:
- Verifying statements like "There are two cats in the image"
- Determining if a statement accurately describes relationships between objects
- Answering complex reasoning questions about visual scenes

Sources:
- [README.md:124]()

## Implementation Patterns

### Input Processing for Multimodal Models

Multimodal models require special processing to handle different types of inputs. The repository shows several approaches:

```mermaid
flowchart TD
    subgraph "Video Processing"
        VID["Raw Video"] --> FS["Frame Sampling"]
        FS --> RE["Resize & Normalize"]
        RE --> TE["Tensor Conversion"]
    end
    
    subgraph "Image Processing"
        IMG["Raw Image"] --> RS["Resize"]
        RS --> NM["Normalize"]
        NM --> TC["Tensor Conversion"]
    end
    
    subgraph "Text Processing"
        TXT["Text Prompt"] --> TK["Tokenization"]
        TK --> AT["Add Special Tokens\n<image>, <video>"]
        AT --> PD["Padding"]
    end
    
    MP["Multimodal Processor"] --> OUT["Model Inputs\n(pixel_values, input_ids, etc.)"]
    VID --> MP
    IMG --> MP
    TXT --> MP
```

For video processing specifically, the repository demonstrates how to sample frames uniformly:

```python
# Example video processing pattern
def read_video_pyav(video_path, start, end):
    # Sample 8 frames uniformly from the video
    container = av.open(video_path)
    # ... processing logic
    return sampled_frames  # Shape: [8, height, width, 3]
```

Sources:
- [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:170-200]()
- [VideoLLaVa/Inference_with_Video_LLaVa.ipynb:256-279]()

### Fine-tuning Multimodal Models

The repository showcases different approaches to fine-tuning multimodal models:

1. **Full Fine-tuning**: Training all model parameters
2. **LoRA/QLoRA**: Using parameter-efficient fine-tuning techniques
3. **PyTorch Lightning**: Simplifying the training loop

```mermaid
flowchart TD
    DP["Dataset Preparation"] --> DL["DataLoader Creation"] 
    DL --> TL["Training Loop"]
    
    subgraph "Training Methods"
        TL --> FF["Full Fine-tuning"]
        TL --> PL["PyTorch Lightning"]
        TL --> LR["LoRA/QLoRA"]
    end
    
    subgraph "Dataset Components"
        CD["Custom Dataset Class"] --> CP["Collate Function"]
        CP --> BP["Batch Processing"]
    end
    
    BP --> DL
```

Key components in fine-tuning:
- Custom dataset classes for multimodal data
- Specialized collate functions for batching
- Training with frameworks like PyTorch Lightning
- Parameter-efficient techniques like LoRA

Sources:
- [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:302-410]()

### Inference with Multimodal Models

The repository demonstrates a common pattern for inference with multimodal models:

```mermaid
flowchart LR
    LP["Load Processor\nand Model"] --> PP["Prepare Inputs\n(images/videos + text)"]
    PP --> PI["Process Inputs"]
    PI --> GE["Generate Response"]
    GE --> PO["Post-process Output"]
```

For example, with VideoLLaVa:
1. Load the model and processor
2. Prepare the video/image and text prompt
3. Process inputs with the processor to get model-compatible format
4. Generate response with model.generate()
5. Decode the output tokens to text

Sources:
- [VideoLLaVa/Inference_with_Video_LLaVa.ipynb:393-421]()
- [InstructBLIP/Inference_with_InstructBLIP.ipynb:103-107]()

## Architectural Patterns

Multimodal models in the repository follow several common architectural patterns:

```mermaid
flowchart TD
    subgraph "Vision-Language Model Architecture"
        VI["Visual Input"] --> VE["Visual Encoder\n(ViT, ResNet, etc.)"]
        TI["Text Input"] --> TE["Text Encoder\n(Transformer)"]
        VE --> FE["Feature Extraction"]
        TE --> FE
        FE --> CM["Cross-Modal Fusion"]
        CM --> DEC["Decoder\n(LLM, Transformer)"]
        DEC --> OUT["Output\n(Text Generation)"]
    end
```

Key components in multimodal architectures:
1. **Visual encoder**: Processes images or video frames (CNN/ViT/etc.)
2. **Text encoder**: Processes text prompts (Transformer-based)
3. **Cross-modal fusion**: Combines visual and textual features
4. **Decoder**: Generates output based on fused representations

Sources:
- [VideoLLaVa/Inference_with_Video_LLaVa.ipynb:18-30]()
- [InstructBLIP/Inference_with_InstructBLIP.ipynb:8-15]()

## Prompt Engineering for Multimodal Models

The multimodal models in this repository often use specific prompt formats:

### VideoLLaVa Prompt Format
```
USER: <video>
[question about video]
ASSISTANT: [model response]
```

### InstructBLIP Prompt Format
```
USER: <image>
[question about image]
ASSISTANT: [model response]
```

These patterns help the model distinguish between user input and model output, and the special tokens (`<video>`, `<image>`) signal the presence of visual content.

Sources:
- [VideoLLaVa/Inference_with_Video_LLaVa.ipynb:349-362]()
- [InstructBLIP/Inference_with_InstructBLIP.ipynb:103-107]()

## Practical Considerations

When working with multimodal models in this repository, consider:

1. **Memory requirements**: These models often require significant GPU memory
2. **Quantization**: Techniques like 4-bit or 8-bit quantization can reduce memory needs
3. **Input limitations**: Most models have limits on input resolution or sequence length
4. **Processing overhead**: Video processing especially can be computationally intensive

```mermaid
flowchart LR
    subgraph "Memory Optimization Techniques"
        Q4["4-bit Quantization"] --> MR["Reduced Memory\nFootprint"]
        Q8["8-bit Quantization"] --> MR
        LoRA["Parameter-Efficient\nFine-tuning"] --> MR
    end
```

Sources:
- [VideoLLaVa/Inference_with_Video_LLaVa.ipynb:39-62]()
- [InstructBLIP/Inference_with_InstructBLIP.ipynb:41-46]()

---

# Page: VideoLLaVa for Video Understanding

# VideoLLaVa for Video Understanding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb](VideoLLaVa/Fine_tune_Video_LLaVa.ipynb)
- [VideoLLaVa/Inference_with_Video_LLaVa.ipynb](VideoLLaVa/Inference_with_Video_LLaVa.ipynb)

</details>



This wiki page documents the VideoLLaVa model implementation and how to fine-tune it for video understanding tasks in the Transformers-Tutorials repository. VideoLLaVa is a multimodal model capable of processing both images and videos as input, and generating text-based responses to queries about video content.

## Overview

VideoLLaVa is an open-source multimodal model that extends the LLaVa architecture to handle video processing. It leverages a universal visual encoder that can seamlessly process both images and videos, enabling it to understand and reason about temporal aspects, object interactions, and other dynamic elements in videos.

The model's primary capabilities include:
- Answering questions about video content
- Understanding temporal relationships in videos
- Performing object tracking and interaction analysis
- Reasoning about actions and events in videos

```mermaid
graph TD
    subgraph "VideoLLaVa Architecture"
        video["Video Input"] --> frames["Frame Extraction"]
        frames --> venc["Vision Encoder"]
        text["Text Prompt"] --> tok["Tokenizer"]
        
        venc --> proj["Multimodal Projector"]
        tok --> llm["Language Model"]
        
        proj --> llm
        llm --> output["Generated Response"]
    end
```

Sources: [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:46-57]()

## Model Architecture

VideoLLaVa combines a vision encoder for processing video frames with a language model (LLaMa-7B) for generating responses. The architecture follows a similar pattern to LLaVa but with specialized components for handling the temporal dimension of videos.

```mermaid
flowchart TD
    subgraph "VideoLLaVa Model Components"
        input["Input: Video + Text Query"] --> vproc["Video Processing"]
        input --> tproc["Text Processing"]
        
        vproc --> vf["Frame Extraction<br>8 uniform frames"]
        vf --> ve["CLIPVisionModel<br>Video Encoder"]
        tproc --> tok["Tokenizer"]
        
        ve --> proj["Multimodal Projector"]
        tok --> lm["Language Model<br>LLaMa-7B"]
        
        proj --> lm
        lm --> out["Output: Text Response"]
    end
```

The model processes videos by:
1. Extracting frames uniformly from the video (typically 8 frames)
2. Passing frames through a vision encoder to extract visual features
3. Projecting visual features into the language model's embedding space
4. Combining visual features with text input using a chat template
5. Generating a text response using the language model

Sources: [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:90-117](), [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:170-201]()

## Data Preparation

Before fine-tuning VideoLLaVa, videos must be properly processed and formatted. The model accepts videos in several formats:
- Arrays/tensors with shape: `(batch-size, frames, channel, height, width)`  
- Lists of arrays with shape: `(frames, channel, height, width)`
- Nested lists of video frames, where each frame is an image

### Video Processing

The repository provides a function `read_video_pyav` that uses PyAV to extract frames from videos. This function extracts 8 uniformly sampled frames from a specified time interval in a video.

```mermaid
flowchart LR
    subgraph "Video Processing Pipeline"
        video["Raw Video File"] --> av["PyAV Extraction"]
        av --> tstamps["Extract Timestamps"]
        tstamps --> interval["Define Start-End Interval"]
        interval --> sample["Sample 8 Uniform Frames"]
        sample --> array["Convert to NumPy Array<br>(8, height, width, 3)"]
    end
```

Sources: [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:170-201]()

### Creating a Custom Dataset

The repository implements a custom `VideoLlavaDataset` class that extends PyTorch's Dataset class. This class handles:
1. Processing videos into the correct format
2. Formatting text prompts for the model
3. Preparing multiple-choice questions and answers

```python
# Example prompt format for multiple-choice questions
prompt = f"USER: <video>\nAnswer the following multiple choice question based on the video. " \
         f"Question: {question}\n {mult_choice}\n ASSISTANT: Answer: {answer}"
```

Sources: [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:333-366]()

### Data Collation

For training and evaluation, specialized collation functions are provided:
- `train_collate_fn`: Prepares batches for training, including creation of labels
- `eval_collate_fn`: Prepares batches for evaluation, without including the expected answer

These functions handle the padding and formatting needed to create batches for the model.

Sources: [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:376-411]()

## Fine-tuning Approaches

Due to the large size of the model (approximately 7 billion parameters), different fine-tuning approaches are available based on available computational resources:

```mermaid
flowchart TD
    subgraph "VideoLLaVa Fine-tuning Approaches"
        model["VideoLLaVa Base Model"] --> ft["Full Fine-tuning"]
        model --> lora["LoRA Fine-tuning"]
        model --> qlora["Q-LoRA Fine-tuning"]
        
        ft --> ftparam["All Parameters Updated<br>~126GB GPU RAM"]
        lora --> loraparam["Base Model Frozen<br>+ Adapter Layers<br>~20GB GPU RAM"]
        qlora --> qloraparam["Quantized Base Model<br>+ Adapter Layers<br>~8GB GPU RAM"]
    end
```

### Full Fine-tuning

This approach updates all parameters of the model, requiring significant GPU memory (~126GB). Flash Attention can be used to speed up training if supported by the hardware.

```python
# Example configuration for full fine-tuning
model = VideoLlavaForConditionalGeneration.from_pretrained(
    MODEL_ID,
    torch_dtype=torch.float16,
    _attn_implementation="flash_attention_2",
    device_map="auto",
)
```

Sources: [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:1340-1348]()

### LoRA (Low-Rank Adaptation)

LoRA freezes the base model weights and only trains low-rank adapter layers, significantly reducing memory requirements. This is a good compromise between performance and resource usage.

Sources: [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:1389-1398]()

### Q-LoRA (Quantized LoRA)

Q-LoRA combines LoRA with model quantization, further reducing memory requirements:
1. The base model is quantized to 4-bit precision
2. LoRA adapter layers are added and trained in float16 precision

```python
# Configuration for Q-LoRA
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
)
```

This approach enables fine-tuning on consumer-grade GPUs with limited VRAM.

Sources: [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:1327-1334](), [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:1389-1398]()

## Training Process

The training process for VideoLLaVa involves:

```mermaid
flowchart TD
    subgraph "VideoLLaVa Training Pipeline"
        data["Video Dataset"] --> split["Train-Test Split"]
        split --> train["Training Dataset"]
        split --> eval["Evaluation Dataset"]
        
        train --> loader["DataLoader with train_collate_fn"]
        eval --> evalloader["DataLoader with eval_collate_fn"]
        
        loader --> optimizer["Optimizer Setup"]
        optimizer --> training["Training Loop"]
        
        evalloader --> validation["Validation"]
        
        training --> validation
        validation --> model["Fine-tuned Model"]
    end
```

### Custom Fine-tuning

When fine-tuning with LoRA or Q-LoRA, a critical step is selecting which layers to adapt. The repository provides a utility function `find_all_linear_names` that identifies appropriate linear layers to apply LoRA, excluding vision model and multimodal projector components.

```python
lora_config = LoraConfig(
    r=8,  # Rank of the adaptation matrices
    lora_alpha=8,  # Scaling factor
    lora_dropout=0.1,
    target_modules=find_all_linear_names(model),  # Automatically find suitable layers
    init_lora_weights="gaussian",
)
```

Sources: [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:1373-1398]()

## Example Usage

### Creating Prompts

VideoLLaVa follows a chat template format for prompts. For multiple-choice questions, the format is:

```
USER: <video>
Answer the following multiple choice question based on the video. 
Question: [question text]
 A. [option A]; B. [option B]; C. [option C]; D. [option D]; 
ASSISTANT: Answer: [answer]
```

This format ensures the model understands that it should process the video and answer the given multiple-choice question.

Sources: [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:363-365]()

### Inference

For inference, the model requires properly processed video frames and a formatted prompt. The process is similar to the training data preparation but without including the expected answer in the prompt.

The model can then generate a response using its `generate()` method, which will autoregressively generate text based on the video and question.

Sources: [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:394-411]()

## Memory Considerations

Fine-tuning VideoLLaVa requires careful consideration of memory usage, as the model has approximately 7 billion parameters:

| Fine-tuning Method | Approximate VRAM Required | Notes |
|-------------------|---------------------------|-------|
| Full Fine-tuning  | ~126GB                   | Updates all parameters, requires high-end hardware |
| LoRA              | ~20GB                    | Freezes base model, adds adapter layers |
| Q-LoRA            | ~8GB                     | Quantizes base model to 4-bit, adds adapter layers |

The choice of method depends on available hardware resources and the specific requirements of the fine-tuning task.

Sources: [VideoLLaVa/Fine_tune_Video_LLaVa.ipynb:1272-1282]()

## Conclusion

VideoLLaVa extends the capabilities of multimodal models to understand and reason about video content. By combining a vision encoder with a powerful language model, it can answer complex questions about videos, understand temporal relationships, and analyze object interactions.

The repository provides comprehensive tools for fine-tuning VideoLLaVa on custom datasets, with options for different computational constraints through full fine-tuning, LoRA, or Q-LoRA approaches.

---

# Page: InstructBLIP for Visual Instruction Tuning

# InstructBLIP for Visual Instruction Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InstructBLIP/.DS_Store](InstructBLIP/.DS_Store)
- [InstructBLIP/Inference_with_InstructBLIP.ipynb](InstructBLIP/Inference_with_InstructBLIP.ipynb)

</details>



## Purpose and Scope

This document explains how to perform inference with InstructBLIP for instruction-guided image understanding. InstructBLIP is a multimodal model that processes visual content based on natural language instructions, enabling more controlled and flexible visual reasoning compared to fixed-task models. This guide focuses specifically on how to use InstructBLIP for inference within the Transformers-Tutorials repository context.

For information about other multimodal models like VideoLLaVa, see [VideoLLaVa for Video Understanding](#7.1).

## Model Architecture

### InstructBLIP Model Overview

```mermaid
flowchart TD
    subgraph "InstructBLIP Architecture"
        img["Input Image"] --> ve["Vision Encoder (ViT)"]
        inst["Instruction Text"] --> te["Text Encoder (Q-Former)"]
        ve --> qf["Query Features"]
        te --> qf
        qf --> llm["Language Model"]
        llm --> resp["Generated Response"]
    end
```

InstructBLIP combines a vision encoder based on Vision Transformer (ViT) with a Q-Former (Query Transformer) that acts as a bridge between visual features and language understanding. The model is instruction-tuned to follow natural language prompts when processing images.

Sources: 

## Inference Pipeline

### Inference Workflow

```mermaid
flowchart LR
    subgraph "InstructBLIP Inference Process"
        img["Load Image"] --> prep["Preprocess Image"]
        inst["Create Instruction"] --> proc["Process Inputs"]
        prep --> proc
        proc --> model["InstructBLIP Model Forward Pass"]
        model --> gen["Text Generation"]
        gen --> post["Postprocess Output"]
        post --> resp["Final Response"]
    end
```

The inference pipeline involves loading an image, formulating an instruction, processing both through the model, and generating a text response that addresses the instruction in the context of the image content.

Sources: 

## Using InstructBLIP

### Setup and Model Initialization

To use InstructBLIP, you first need to install the necessary dependencies and initialize the model:

```python
# Install required packages
!pip install transformers pillow torch

# Import necessary modules
from transformers import InstructBLIPProcessor, InstructBLIPForConditionalGeneration
from PIL import Image
import torch

# Initialize model and processor
processor = InstructBLIPProcessor.from_pretrained("Salesforce/instructblip-vicuna-7b")
model = InstructBLIPForConditionalGeneration.from_pretrained("Salesforce/instructblip-vicuna-7b")

# Move to GPU if available
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = model.to(device)
```

### Basic Inference Example

Here's how to perform a basic inference with InstructBLIP:

```python
# Load an image
image = Image.open("example_image.jpg")

# Define your instruction
instruction = "Describe what you see in this image in detail."

# Process inputs
inputs = processor(images=image, text=instruction, return_tensors="pt").to(device)

# Generate response
outputs = model.generate(**inputs, max_length=200)

# Decode the generated output
generated_text = processor.batch_decode(outputs, skip_special_tokens=True)[0]
print(generated_text)
```

### Model to Code Mapping

```mermaid
graph TD
    subgraph "Code Architecture"
        proc["InstructBLIPProcessor"] --> prep["prepare_inputs"]
        model["InstructBLIPForConditionalGeneration"] --> ve["vision_model"]
        model --> qf["qformer"]
        model --> lm["language_model"]
        ve --> feat["vision_features"]
        feat --> qf
        qf --> qfout["qformer_outputs"]
        qfout --> lm
        lm --> gen["generate()"]
    end
```

Sources: 

## Instruction Types and Use Cases

InstructBLIP can handle a variety of instruction types for different visual understanding tasks:

| Instruction Type | Example | Use Case |
|-----------------|---------|----------|
| Open-ended description | "Describe this image." | General image understanding |
| Specific questions | "What is the color of the car?" | Visual question answering |
| Counting | "How many people are in the image?" | Object counting |
| Reasoning | "Why might this be a dangerous situation?" | Visual reasoning |
| Attribute analysis | "Is this photo taken indoors or outdoors?" | Scene understanding |
| Comparative | "What's the difference between the two objects?" | Visual comparison |

### Instruction Template Examples

```mermaid
graph LR
    subgraph "Instruction Templates"
        vqa["Question: {question} Answer:"] --> vqatask["Visual QA"]
        caption["Please describe this image in detail."] --> captask["Detailed Captioning"]
        reasoning["Look at the image and explain if {hypothesis} is true or false."] --> reastask["Visual Reasoning"]
        counting["Count the number of {object} in this image."] --> counttask["Object Counting"]
    end
```

Sources: 

## Advanced Usage

### Controlling Generation Parameters

You can control the generation process by adjusting various parameters:

```python
outputs = model.generate(
    **inputs,
    max_length=200,        # Maximum length of generated text
    min_length=30,         # Minimum length of generated text
    num_beams=5,           # Beam search size
    temperature=0.7,       # Controls randomness (lower = more deterministic)
    top_p=0.9,             # Nucleus sampling parameter
    repetition_penalty=1.2 # Penalizes token repetition
)
```

### Batch Processing

For processing multiple images with different instructions:

```python
# Load multiple images
images = [Image.open("image1.jpg"), Image.open("image2.jpg")]

# Define different instructions for each image
instructions = [
    "What color is the car in this image?",
    "How many people are visible in this image?"
]

# Process batch
inputs = processor(images=images, text=instructions, return_tensors="pt", padding=True).to(device)
outputs = model.generate(**inputs, max_length=50)

# Decode generated responses
generated_texts = processor.batch_decode(outputs, skip_special_tokens=True)
for i, text in enumerate(generated_texts):
    print(f"Response {i+1}: {text}")
```

## Integration with Transformers Ecosystem

```mermaid
graph TD
    subgraph "Hugging Face Transformers Integration"
        tr["transformers.models.instructblip"] --> proc["InstructBLIPProcessor"]
        tr --> model["InstructBLIPForConditionalGeneration"]
        
        proc --> tok["Tokenizer"]
        proc --> vp["Vision Processor"]
        
        model --> ve["Vision Encoder"]
        model --> qf["QFormer"]
        model --> lm["Language Model"]
        
        tr --> pipe["pipeline('image-to-text')"]
        proc --> pipe
        model --> pipe
    end
```

Sources: 

## Performance Considerations

When using InstructBLIP, consider these performance factors:

| Consideration | Impact | Recommendation |
|---------------|--------|----------------|
| Model Size | Larger models (e.g., 7B vs 13B parameters) provide better quality but require more memory | Choose model size based on available hardware |
| Image Resolution | Higher resolution provides more visual details but increases processing time | Balance resolution with speed requirements |
| Generation Parameters | Parameters like beam size and max length affect both quality and speed | Tune based on application needs |
| Batch Size | Larger batches improve throughput but require more memory | Adjust based on available GPU memory |

## Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Out of Memory | Model too large for available GPU | Use smaller model variant or reduce batch size |
| Slow Inference | Unoptimized parameters | Use mixed precision (fp16), adjust beam size |
| Irrelevant Responses | Unclear instructions | Refine prompts to be more specific |
| Generic Responses | Temperature too low | Increase temperature parameter for more diverse outputs |

## Conclusion

InstructBLIP provides a flexible framework for instruction-guided visual understanding. By combining the capabilities of vision transformers with powerful language models, it enables a wide range of applications from visual question answering to detailed image analysis, all controlled through natural language instructions.

This approach represents a significant advancement in multimodal AI by allowing users to interact with vision models using natural language instructions without requiring task-specific fine-tuning.