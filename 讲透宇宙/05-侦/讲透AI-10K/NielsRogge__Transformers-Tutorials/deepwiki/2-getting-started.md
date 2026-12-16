<!-- source: DeepWiki mcp.deepwiki.com · repo NielsRogge/Transformers-Tutorials · page 2 Getting Started · fetched 2026-11-19 -->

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

