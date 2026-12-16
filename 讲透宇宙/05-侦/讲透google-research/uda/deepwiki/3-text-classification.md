<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/uda · page 3 Text Classification · fetched 2026-11-24 -->

# Text Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [text/augmentation/word_level_augment.py](text/augmentation/word_level_augment.py)
- [text/scripts/download.sh](text/scripts/download.sh)

</details>



This page documents the text classification implementation within the UDA (Unsupervised Data Augmentation) codebase. UDA is a semi-supervised learning method that leverages unlabeled data to improve model performance, particularly when only a small amount of labeled data is available.

For image classification implementation details, see [Image Classification](#2).

## System Overview

UDA for text classification uses BERT (Bidirectional Encoder Representations from Transformers) as the base model and implements a consistency training framework that enforces similar predictions between original and augmented versions of the same text samples. The system has demonstrated remarkable results on text classification tasks like IMDB sentiment analysis, achieving 95.8% accuracy with only 20 labeled examples.

```mermaid
flowchart TD
    subgraph "UDA Text Classification System"
        A["Data Acquisition"] --> B["Preprocessing"]
        B --> C["Text Augmentation"]
        C --> D["UDA Training"]
        D --> E["Evaluation"]
        
        C --> C1["Back Translation"]
        C --> C2["Word-level Augmentation"]
        
        D --> D1["Supervised Loss"]
        D --> D2["Unsupervised Loss"]
    end
```

Sources: [README.md:107-141]()

## Data Processing Pipeline

The text classification pipeline begins with downloading necessary datasets and pre-trained models, followed by preprocessing steps to prepare the data for training.

```mermaid
flowchart LR
    subgraph "Text Data Processing"
        A["Download Script
        scripts/download.sh"] --> B["Raw Data & Models"]
        B --> C["Preprocessing
        scripts/prepro.sh"]
        C --> D["Training Data Format"]
        
        B1["IMDB Dataset"] --> B
        B2["Pre-trained BERT"] --> B
        B3["Back-translated Data"] --> B
        
        D --> D1["Labeled Examples"]
        D --> D2["Unlabeled Examples"]
        D --> D3["Augmented Examples"]
    end
```

Sources: [text/scripts/download.sh:1-46](), [README.md:125-140]()

### Data Acquisition

The system uses the `download.sh` script to obtain:

1. Pre-trained BERT models:
   - BERT base (uncased_L-12_H-768_A-12)
   - Fine-tuned BERT large (optional, for state-of-the-art performance)

2. Training data:
   - IMDB sentiment analysis dataset 
   - Pre-generated back-translated versions of the data

Sources: [text/scripts/download.sh:17-45]()

### Preprocessing

After downloading, the preprocessing step:

1. Converts the raw IMDB data to CSV format
2. Tokenizes and formats the text for BERT input
3. Prepares labeled and unlabeled splits

The sequence length (`max_seq_length`) is an important parameter during preprocessing, with longer sequences providing better performance but requiring more memory.

Sources: [README.md:112-123]()

## Text Augmentation Techniques

UDA uses two primary text augmentation methods: back translation and word-level augmentation.

```mermaid
flowchart TD
    subgraph "Text Augmentation Methods"
        A["Original Text"] --> B["Augmentation Selection"]
        B -->|"Back Translation"| C["Back Translation Pipeline"]
        B -->|"Word-level Augmentation"| D["Word Replacement Strategies"]
        
        C --> C1["English → French
        Translation"]
        C1 --> C2["French → English
        Translation"]
        C2 --> C3["Paraphrased Text"]
        
        D --> D1["UnifRep
        Uniform Word Replacement"]
        D --> D2["TfIdfWordRep
        TF-IDF Based Replacement"]
    end
```

Sources: [README.md:163-193](), [text/augmentation/word_level_augment.py:16-248]()

### Back Translation

Back translation generates paraphrased versions of text by translating it to an intermediate language (French) and then back to the original language (English). This creates semantically equivalent but syntactically diverse variations.

Key parameters:
- `sampling_temp`: Controls the diversity vs. quality trade-off (recommended values: 0.6-0.9)
- `replicas`: For parallel processing of large datasets

Back translation is implemented using the Tensor2Tensor library and a pre-trained translation model.

Sources: [README.md:163-198]()

### Word-Level Augmentation

The system implements two word-level augmentation strategies:

1. **Uniform Replacement (UnifRep)**: 
   - Randomly replaces words with uniform probability
   - Implemented in the `UnifRep` class
   - Controlled by `token_prob` parameter (probability of replacing each token)

2. **TF-IDF Based Replacement (TfIdfWordRep)**:
   - Replaces words based on their TF-IDF scores
   - Words with lower TF-IDF scores (less important) are more likely to be replaced
   - Provides more semantically reasonable augmentations

```mermaid
flowchart LR
    subgraph "Word-Level Augmentation Process"
        A["Input Example"] --> B["Augmentation Selection"]
        B -->|"unif-{prob}"| C["UnifRep"]
        B -->|"tf_idf-{prob}"| D["TfIdfWordRep"]
        
        C --> C1["Random Word
        Replacement"]
        D --> D1["Compute TF-IDF
        Scores"]
        D1 --> D2["Replace
        Lower-Importance Words"]
        
        C1 --> E["Augmented Example"]
        D2 --> E
    end
```

Sources: [text/augmentation/word_level_augment.py:16-248]()

## Training Process

The UDA training process combines supervised and unsupervised loss components. The model is trained using both a small amount of labeled data and a large amount of unlabeled data.

```mermaid
flowchart TD
    subgraph "UDA Training Process"
        A["Training Data"] --> B["Split"]
        B --> C["Labeled Data"]
        B --> D["Unlabeled Data"]
        
        C --> E["Supervised Training
        Cross-Entropy Loss"]
        
        D --> F["Original Examples"]
        D --> G["Augmentation"]
        G --> H["Augmented Examples"]
        
        F --> I["Model Predictions
        on Original"]
        H --> J["Model Predictions
        on Augmented"]
        
        I --> K["Consistency Loss
        KL Divergence"]
        J --> K
        
        E --> L["Total Loss"]
        K -->|"unsup_coeff"| L
        
        L --> M["Model Update"]
    end
```

Sources: [README.md:202-219]()

The training process includes:

1. **Supervised Loss**: Standard cross-entropy loss on labeled examples
2. **Unsupervised Loss**: Consistency loss between predictions on original and augmented unlabeled examples
3. **Total Loss**: Weighted combination of supervised and unsupervised losses with `unsup_coeff` parameter

Additional optimization techniques:
- **Confidence-based masking**: Only applies consistency loss to high-confidence predictions (controlled by `uda_confidence_thresh`)
- **Softmax temperature control**: Adjusts sharpness of softmax distribution (controlled by `uda_softmax_temp`)

Sources: [README.md:202-219]()

## Execution Options

The system supports training on both GPU and TPU hardware:

### GPU Training

For GPU training with limited memory (e.g., 11GB):
- Use shorter sequence lengths (e.g., `max_seq_length=128`)
- Use smaller batch sizes (e.g., `train_batch_size=8`)
- Use BERT base model

Command for baseline training:
```
bash scripts/run_base.sh --max_seq_length=${MAX_SEQ_LENGTH}
```

Command for UDA training:
```
bash scripts/run_base_uda.sh --train_batch_size=8 --max_seq_length=${MAX_SEQ_LENGTH}
```

Sources: [README.md:111-142]()

### TPU Training

For state-of-the-art performance using TPU:
- Use longer sequence lengths (e.g., `max_seq_length=512`)
- Use BERT large model fine-tuned on in-domain data
- Utilize higher batch sizes

Command for TPU-based UDA training:
```
bash train_large_ft_uda_tpu.sh
```

Sources: [README.md:144-161]()

## Performance Considerations

Key hyperparameters affecting performance:

1. **Sequence Length**: Longer sequences typically yield better results but require more memory
2. **Unsupervised Loss Weight** (`unsup_coeff`): Recommended value is 1
3. **Learning Rate**: Should be lower than in pure supervised learning
4. **Augmentation Parameters**:
   - For back translation: `sampling_temp` between 0.7-0.9
   - For word-level augmentation: `token_prob` controls replacement frequency
5. **Batch Size**: Larger batch sizes for unsupervised objective often improve performance

Sources: [README.md:202-219]()

## Results

The UDA text classification implementation achieves remarkable results compared to prior methods:

| Model | Number of labeled examples | Error rate |
|------|:------------------------:|:--------:|
| Mixed VAT (Previous SOTA) | 25,000 | 4.32 |
| BERT | 25,000 | 4.51 |
| UDA | **20** | **4.20** |

When using BERT large with TPU training, UDA achieves 95.3% - 95.9% accuracy on IMDB.

Sources: [README.md:9-16](), [README.md:159-161]()

---

