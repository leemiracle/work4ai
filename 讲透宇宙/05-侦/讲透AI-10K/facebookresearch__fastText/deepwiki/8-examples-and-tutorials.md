<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fastText · page 8 Examples and Tutorials · fetched 2026-11-19 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [classification-example.sh](classification-example.sh)
- [quantization-example.sh](quantization-example.sh)
- [wikifil.pl](wikifil.pl)
- [word-vector-example.sh](word-vector-example.sh)

</details>



This page provides practical examples and tutorials for using the fastText library, demonstrating its core functionalities through working examples. The examples cover word vector training, text classification, and model quantization. For detailed information about specific components of fastText, see [Core Components](#2) and [Advanced Features](#5).

## Overview of Example Scripts

FastText includes several example scripts that demonstrate its key capabilities:

| Script | Purpose | Use Case |
|--------|---------|----------|
| word-vector-example.sh | Training word embeddings | Understanding semantic relationships between words |
| classification-example.sh | Text classification | Categorizing documents into predefined classes |
| quantization-example.sh | Model compression | Reducing model size while maintaining performance |

These scripts provide end-to-end workflows that include data preparation, model training, and evaluation.

## Word Vector Training Example

The word vector example demonstrates how to train word embeddings using the skipgram model on Wikipedia data.

### Word Vector Training Workflow

```mermaid
flowchart TD
    A["Download Data"]-->B["Preprocess Text"]
    B-->C["Train skipgram Model"]
    C-->D["Evaluate on Word Similarity"]
    
    subgraph "Data Preparation"
        A
        B
    end
    
    subgraph "Model Training"
        C
    end
    
    subgraph "Evaluation"
        D
    end
```

Sources: [word-vector-example.sh:1-40]()

The script performs the following steps:
1. Downloads the enwik9 dataset (Wikipedia data) and the Stanford Rare Word (RW) dataset for evaluation
2. Preprocesses the Wikipedia data using the `wikifil.pl` script
3. Trains a skipgram model with subword information
4. Evaluates the model on the word similarity task

Key parameters for training:
- Dimension: 100
- Learning rate: 0.025
- Window size: 5
- Negative samples: 5
- Character n-grams: min=3, max=6

For a more detailed tutorial on word vectors, see [Word Vector Examples](#8.1).

## Text Classification Example

The classification example shows how to build a text classifier using the DBpedia dataset.

### Text Classification Workflow

```mermaid
flowchart TD
    A["Download Dataset"]-->B["Normalize Text"]
    B-->C["Train Classifier"]
    C-->D["Test Model"]
    D-->E["Make Predictions"]
    
    subgraph "Data Preparation"
        A
        B
    end
    
    subgraph "Model Training"
        C
    end
    
    subgraph "Evaluation & Usage"
        D
        E
    end
```

Sources: [classification-example.sh:1-42]()

The script demonstrates:
1. Downloading the DBpedia dataset
2. Preprocessing text with the `normalize_text` function
3. Training a supervised model for text classification
4. Evaluating model accuracy
5. Making predictions on test data

Key parameters used:
- Dimension: 10
- Learning rate: 0.1
- Word n-grams: 2
- Training epochs: 5

For a more comprehensive guide on text classification, see [Text Classification Examples](#8.2).

## Model Quantization Example

The quantization example demonstrates how to compress a trained model while maintaining performance.

### Quantization Workflow

```mermaid
flowchart TD
    A["Train Full Model"]-->B["Quantize Model"]
    B-->C["Test Original Model"]
    B-->D["Test Quantized Model"]
    C-->E["Compare Size & Performance"]
    D-->E
    
    subgraph "Original Model"
        A
        C
    end
    
    subgraph "Quantized Model"
        B
        D
    end
    
    subgraph "Analysis"
        E
    end
```

Sources: [quantization-example.sh:1-41]()

The quantization process:
1. Trains a standard supervised model (same as in the classification example)
2. Applies quantization to reduce model size
3. Tests both the original and quantized models
4. Compares model sizes and performance metrics

Key quantization parameters:
- qnorm: Quantize the normalization factors
- retrain: Fine-tune the model after quantization
- cutoff: Limit on the number of words in the dictionary

The example typically shows a significant reduction in model size (often 4-10x smaller) with minimal loss in accuracy.

## Text Preprocessing

All examples include text preprocessing steps essential for optimal fastText performance.

### Wikipedia Preprocessing

The `wikifil.pl` script cleans Wikipedia XML dumps by:
- Converting text to lowercase
- Removing XML tags, references, tables, and special characters
- Spelling out digits (e.g., "9" becomes "nine")
- Preserving only lowercase letters and spaces

Sources: [wikifil.pl:1-58]()

### Classification Text Normalization

The `normalize_text` function in the classification examples:
- Converts text to lowercase
- Adds label prefixes (`__label__`)
- Handles punctuation by adding spaces around it
- Removes extra spaces
- Randomizes the order of examples

Sources: [classification-example.sh:10-19](), [quantization-example.sh:1-10]()

## FastText Command Reference

The example scripts use different fastText commands for different tasks:

```mermaid
flowchart TD
    A["fasttext"]-->B["skipgram"]
    A-->C["supervised"]
    A-->D["print-word-vectors"]
    A-->E["test"]
    A-->F["predict"]
    A-->G["quantize"]
    
    B-->H["word-vector-example.sh"]
    C-->I["classification-example.sh"]
    D-->H
    E-->I
    E-->J["quantization-example.sh"]
    F-->I
    G-->J
```

Common fastText commands demonstrated in the examples:
- `skipgram`: Train word vectors using the skipgram model
- `supervised`: Train a text classifier
- `print-word-vectors`: Output vectors for words
- `test`: Evaluate a model's performance
- `predict`: Make predictions on new data
- `quantize`: Compress a trained model

Sources: [word-vector-example.sh:31-37](), [classification-example.sh:37-41](), [quantization-example.sh:28-37]()

## Comparison of Example Parameters

The examples showcase different parameter configurations depending on the task:

| Parameter | Word Vectors | Text Classification | Purpose |
|-----------|--------------|---------------------|---------|
| dim | 100 | 10 | Embedding dimension |
| lr | 0.025 | 0.1 | Learning rate |
| wordNgrams | N/A | 2 | Word n-gram features |
| minCount | 5 | 1 | Minimum word count |
| epoch | 1 | 5 | Training epochs |
| loss | ns (negative sampling) | softmax (default) | Loss function |
| minn/maxn | 3/6 | N/A | Character n-gram range |

These parameters can be customized for specific use cases and datasets. For more advanced configuration options, see [Command Line Interface](#2.4).

## Example Data Flow

The following diagram shows how data flows through the fastText system in the example scripts:

```mermaid
flowchart LR
    A["Raw Data"]-->B["Preprocessed Text"]
    B-->C["Dictionary"]
    B-->D["Training"]
    C-->D
    D-->E["Model (.bin)"]
    E-->F["Evaluation"]
    E-->G["Prediction"]
    E-->H["Quantization"]
    H-->I["Compressed Model (.ftz)"]
    I-->F
    I-->G
```

This data flow is consistent across all examples, with variations in the specific preprocessing steps and model types.

Sources: [word-vector-example.sh:16-33](), [classification-example.sh:27-41](), [quantization-example.sh:18-37]()

## Next Steps

After working through these examples, you can:

1. Experiment with different parameters to optimize for your specific task
2. Apply the models to your own datasets
3. Use the trained models in applications via the FastText APIs
4. Explore advanced features like automatic hyperparameter tuning

For more information on integrating FastText into your applications, see [Python Interface](#6.1) and [WebAssembly Interface](#6.2).

---

