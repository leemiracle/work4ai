<!-- source: DeepWiki mcp.deepwiki.com · repo NielsRogge/Transformers-Tutorials · page 4 NLP Models and Tasks · fetched 2026-11-19 -->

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

