<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fastText · page 5 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/crawl-vectors.md](docs/crawl-vectors.md)
- [docs/english-vectors.md](docs/english-vectors.md)
- [docs/language-identification.md](docs/language-identification.md)

</details>



This document provides detailed information about the advanced features available in the fastText library that go beyond basic training and usage. It covers model quantization for efficient storage, automated hyperparameter optimization, and the utilization of pre-trained word vectors. For information about basic training algorithms, see [Training Algorithms](#4).

## 1. Model Quantization

Model quantization is a technique implemented in fastText to reduce model size while preserving most of the performance. This feature is particularly valuable for deployment in resource-constrained environments or mobile applications.

### 1.1 Overview of Quantization

Quantization in fastText works by reducing the precision of the model's weights, specifically in the input and output matrices which typically consume the most memory. Instead of storing full precision floating-point values, the quantization process maps these values to a smaller set of representatives.

```mermaid
flowchart LR
    subgraph "Quantization Process"
        A["Original Model (Large)"] --> B["Quantization Process"]
        B --> C["Quantized Model (Small)"]
    end
    
    subgraph "Matrix Transformation"
        D["Dense Matrix\n(32-bit floats)"] --> E["Product Quantizer"]
        E --> F["Quantized Matrix\n(compressed representation)"]
    end
    
    A -.-> D
    C -.-> F
```

Sources: docs/crawl-vectors.md

### 1.2 Implementation Details

The quantization mechanism relies on the `ProductQuantizer` class which implements vector quantization for dimensionality reduction. It divides each vector into segments and quantizes each segment separately.

```mermaid
classDiagram
    class FastText {
        quantize(args)
    }
    class ProductQuantizer {
        dim
        dsub
        nbits
        ksub
        compute_code(x)
        quantize(x)
    }
    class QuantMatrix {
        m
        n
        codeSize
        codes
        centroids
        at(i, j)
    }
    
    FastText --> ProductQuantizer : uses
    FastText --> QuantMatrix : creates
    ProductQuantizer --> QuantMatrix : configures
```

The quantization process typically reduces model size by 8-10x with minimal loss in accuracy.

### 1.3 How to Use Quantization

Quantization can be applied to pre-trained models through both the command-line interface and the Python API:

**Command Line Usage:**
```
$ ./fasttext quantize -input model.bin -output model.ftz
```

**Python API Usage:**
```python
import fasttext

# Load existing model
model = fasttext.load_model('model.bin')

# Quantize the model
model.quantize(input='model.bin', output='model.ftz')
```

## 2. Automatic Hyperparameter Tuning

fastText includes a feature for automatically optimizing hyperparameters to improve model performance without manual trial and error.

### 2.1 Overview of Hyperparameter Tuning

The automatic hyperparameter tuning system explores different configuration settings to find an optimal set of parameters for a specific task and dataset.

```mermaid
flowchart TD
    A["Input Dataset"] --> B["Autotune Module"]
    B --> C["Parameter Exploration"]
    C --> D["Model Training with Various Parameters"]
    D --> E["Performance Evaluation"]
    E --> F["Parameter Selection"]
    F --> G["Optimized Model"]
    
    subgraph "Parameters Explored"
        H["Learning Rate"]
        I["Word n-grams"]
        J["Dimension"]
        K["Epoch Count"]
    end
    
    C --- H
    C --- I
    C --- J
    C --- K
```

### 2.2 Implementation and Usage

fastText's autotune functionality evaluates different parameter combinations using a validation set. It optimizes for the best F1 score in classification tasks or lowest loss in word vector training.

**Command Line Usage:**
```
$ ./fasttext supervised -input train.txt -output model -autotune-validation valid.txt
```

**Python API Usage:**
```python
import fasttext

# Train with autotune
model = fasttext.train_supervised(
    input='train.txt',
    autotuneValidationFile='valid.txt'
)
```

## 3. Pre-trained Word Vectors

fastText provides extensive collections of pre-trained word vectors in multiple languages, saving users the computational expense of training their own.

### 3.1 Available Pre-trained Models

fastText offers word vectors for 157 languages, trained on Common Crawl and Wikipedia data, as well as specialized English word vectors.

```mermaid
flowchart TD
    A["Pre-trained Word Vectors"] --> B["Multilingual Vectors\n(157 languages)"]
    A --> C["English Vectors"]
    A --> D["Language Identification Models"]
    
    B --> E["Wikipedia + Common Crawl\n300 dimensions"]
    
    C --> F["wiki-news-300d-1M"]
    C --> G["crawl-300d-2M"]
    
    D --> H["lid.176.bin\n(126MB)"]
    D --> I["lid.176.ftz\n(917KB compressed)"]
```

Sources: docs/crawl-vectors.md, docs/english-vectors.md, docs/language-identification.md

### 3.2 Using Pre-trained Vectors

Pre-trained vectors can be easily downloaded and used through the Python API or command line:

```python
# Python download and usage
import fasttext.util
fasttext.util.download_model('en', if_exists='ignore')
ft = fasttext.load_model('cc.en.300.bin')
word_vector = ft.get_word_vector('hello')
```

The models are available in both binary (.bin) format and text (.vec) format. Binary models support querying vectors for out-of-vocabulary words due to subword information.

### 3.3 Dimension Reduction for Pre-trained Vectors

fastText provides functionality to reduce the dimensionality of pre-trained word vectors, which helps when working with models in memory-constrained environments:

```mermaid
flowchart LR
    A["Original Vector\n(300 dimensions)"] --> B["Dimension\nReducer"]
    B --> C["Reduced Vector\n(100 dimensions)"]
    
    subgraph "Implementation"
        D["fasttext.util.reduce_model()"]
    end
    
    B --- D
```

Sources: docs/crawl-vectors.md

**Example usage:**
```python
import fasttext
import fasttext.util

# Load model
ft = fasttext.load_model('cc.en.300.bin')

# Reduce dimensions
fasttext.util.reduce_model(ft, 100)

# Use or save reduced model
ft.save_model('cc.en.100.bin')
```

## 4. Language Identification

fastText includes pre-trained models for identifying the language of text, supporting 176 languages in the standard model and 218 languages in the newer NLLB model.

### 4.1 Available Models

Two main language identification models are available:
- `lid.176.bin` (126MB): More accurate but larger
- `lid.176.ftz` (917KB): Compressed version with slightly lower accuracy
- `lid218e.bin` (1.2GB): Newer model from the NLLB project with more languages

### 4.2 Implementation and Usage

Language identification operates as a text classification model where each language is a separate class.

```python
# Example usage
import fasttext

# Load model
model = fasttext.load_model('lid.176.bin')

# Predict language
predictions = model.predict("Hello, world!")  # Returns ('__label__en',)
```

The model returns language labels with ISO codes, and can also provide probability scores for multiple potential languages.

## Summary

fastText's advanced features extend its capabilities beyond basic word embeddings and text classification. The quantization functionality enables efficient model deployment, automatic hyperparameter tuning simplifies the training process, and pre-trained vectors for numerous languages allow immediate application without extensive training. These features make fastText a versatile tool for both research and production NLP applications.

```mermaid
flowchart TD
    A["fastText Advanced Features"] --> B["Model\nQuantization"]
    A --> C["Hyperparameter\nTuning"]
    A --> D["Pre-trained\nWord Vectors"]
    A --> E["Language\nIdentification"]
    
    B --> B1["ProductQuantizer"]
    B --> B2["QuantMatrix"]
    
    C --> C1["Automated Parameter\nSelection"]
    
    D --> D1["Multilingual Vectors"]
    D --> D2["Dimension Reduction"]
    
    E --> E1["Language Classification"]
    E --> E2["Probability Scoring"]
```

Sources: docs/crawl-vectors.md, docs/language-identification.md, docs/english-vectors.md

---

