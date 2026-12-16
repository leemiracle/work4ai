<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tflite-support · page 4 Text Tasks · fetched 2026-11-17 -->

# Text Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_lite_support/cc/task/text/nlclassifier/BUILD](tensorflow_lite_support/cc/task/text/nlclassifier/BUILD)
- [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc](tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc)
- [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h](tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h)
- [tensorflow_lite_support/ios/task/text/nlclassifier/Sources/TFLNLClassifier.h](tensorflow_lite_support/ios/task/text/nlclassifier/Sources/TFLNLClassifier.h)
- [tensorflow_lite_support/ios/task/text/nlclassifier/Tests/TFLNLClassifierTest.m](tensorflow_lite_support/ios/task/text/nlclassifier/Tests/TFLNLClassifierTest.m)
- [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/text/nlclassifier/NLClassifier.java](tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/text/nlclassifier/NLClassifier.java)
- [tensorflow_lite_support/java/src/native/task/text/nlclassifier/nl_classifier_jni.cc](tensorflow_lite_support/java/src/native/task/text/nlclassifier/nl_classifier_jni.cc)
- [tensorflow_lite_support/python/task/processor/proto/search_options_pb2.py](tensorflow_lite_support/python/task/processor/proto/search_options_pb2.py)
- [tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py](tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py)
- [tensorflow_lite_support/python/task/text/BUILD](tensorflow_lite_support/python/task/text/BUILD)
- [tensorflow_lite_support/python/task/text/pybinds/BUILD](tensorflow_lite_support/python/task/text/pybinds/BUILD)
- [tensorflow_lite_support/python/task/text/pybinds/_pywrap_text_searcher.cc](tensorflow_lite_support/python/task/text/pybinds/_pywrap_text_searcher.cc)
- [tensorflow_lite_support/python/task/text/text_searcher.py](tensorflow_lite_support/python/task/text/text_searcher.py)
- [tensorflow_lite_support/python/task/vision/image_searcher.py](tensorflow_lite_support/python/task/vision/image_searcher.py)
- [tensorflow_lite_support/python/test/task/text/BUILD](tensorflow_lite_support/python/test/task/text/BUILD)
- [tensorflow_lite_support/python/test/task/text/text_searcher_test.py](tensorflow_lite_support/python/test/task/text/text_searcher_test.py)
- [tensorflow_lite_support/python/test/task/vision/image_searcher_test.py](tensorflow_lite_support/python/test/task/vision/image_searcher_test.py)

</details>



This document provides an overview of the text-related task libraries in the TensorFlow Lite Support framework. These libraries enable natural language processing (NLP) capabilities in mobile and edge devices using TensorFlow Lite models.

## Overview

Text Tasks are specialized APIs for processing and analyzing text data. They provide high-level interfaces that handle the complexities of text preprocessing, model inference, and result postprocessing. The Text Tasks build upon the core architecture of the TensorFlow Lite Support library and provide consistent APIs across multiple platforms (C++, Python, Java/Android, iOS).

```mermaid
graph TD
    subgraph "Text Tasks Library"
        NLC["NLClassifier"] --> BaseText["Base Text Task API"]
        BNLC["BertNLClassifier"] --> BaseText
        TE["TextEmbedder"] --> BaseText
        TS["TextSearcher"] --> BaseText
        BQA["BertQuestionAnswerer"] --> BaseText
        BCLU["BertCLUAnnotator"] --> BaseText
        
        BaseText --> CoreAPI["Base Task API"]
    end
    
    subgraph "Core Components"
        CoreAPI --> TFLite["TFLite Engine"]
        TFLite --> ModelInference["Model Inference"]
        
        Preprocessors["Text Preprocessors"] --> BaseText
        Postprocessors["Text Postprocessors"] --> BaseText
    end
    
    subgraph "Platform Bindings"
        BaseText --> CPP["C++ API"]
        CPP --> Python["Python API"]
        CPP --> Java["Java/Android API"]
        CPP --> iOS["iOS API"]
    end
    
    Input["Text Input"] --> Preprocessors
    Postprocessors --> Results["Classification/Embedding/Search Results"]
```

Sources: [tensorflow_lite_support/python/task/text/BUILD:1-89](), [tensorflow_lite_support/cc/task/text/nlclassifier/BUILD:1-44]()

## Supported Text Tasks

The following text processing tasks are currently supported:

| Task | Description | Primary Classes | Use Cases |
|------|-------------|-----------------|-----------|
| Text Classification | Categorizes text into predefined classes | NLClassifier, BertNLClassifier | Sentiment analysis, content categorization, language detection |
| Text Embedding | Generates vector representations of text | TextEmbedder | Semantic similarity, feature extraction |
| Text Search | Finds semantically similar text using embeddings | TextSearcher | Semantic search, recommendation systems |
| Question Answering | Extracts answers from text given a question | BertQuestionAnswerer | Information extraction, conversational AI |
| Language Understanding | Identifies intents and entities in text | BertCLUAnnotator | Voice assistants, chatbots |

Sources: [tensorflow_lite_support/python/task/text/BUILD:8-88]()

## Architecture and Implementation

Text Tasks are implemented with a layered architecture that ensures consistency across platforms while allowing for platform-specific optimizations.

```mermaid
graph TD
    subgraph "Text Processing Pipeline"
        Input["Text Input"] --> Tokenization["Tokenization"]
        Tokenization --> ModelInputs["Model Input Tensors"]
        ModelInputs --> InferenceEngine["TFLite Inference Engine"]
        InferenceEngine --> RawOutputs["Raw Model Outputs"]
        RawOutputs --> Postprocessing["Postprocessing"]
        Postprocessing --> TaskResults["Task Results (Categories/Embeddings/Answers)"]
    end
    
    subgraph "Implementation Layers"
        CPP["C++ Core Implementation"] --> PB["Python Bindings (Pybind11)"]
        CPP --> JNI["Java Native Interface"]
        CPP --> OBJC["Objective-C++ Bridge"]
        
        PB --> PyAPI["Python APIs"]
        JNI --> JavaAPI["Java/Android APIs"]
        OBJC --> iOSAPI["iOS APIs"]
    end
    
    Tokenization -.- Regex["RegexTokenizer"]
    Tokenization -.- BertTokenizer["BertTokenizer"]
    Postprocessing -.- ClassPostProcessor["Classification Postprocessor"]
    Postprocessing -.- EmbeddingPostProcessor["Embedding Postprocessor"]
```

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:128-146](), [tensorflow_lite_support/python/task/text/pybinds/BUILD:10-102]()

### Core Components

#### 1. NLClassifier

The NLClassifier API enables text classification tasks. It supports various model architectures that take text input and output class probabilities.

```mermaid
graph LR
    subgraph "NLClassifier Workflow"
        Text["Text Input"] --> Preprocess["RegexPreprocessor"]
        Preprocess --> ModelInference["TFLite Model Inference"]
        ModelInference --> Scores["Output Scores Tensor"]
        Scores --> BuildResults["Build Results"]
        Labels["Output Labels/Metadata"] --> BuildResults
        BuildResults --> Categories["Categories with Scores"]
    end
```

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:116-188](), [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.h:86-188]()

Key features:
- Supports various input types (string or tokenized integers)
- Handles models with different output types (float, int, bool)
- Can extract labels from model metadata or from a separate output tensor
- Compatible with quantized models

#### 2. Text Embedding and Search

TextEmbedder generates vector representations of text, while TextSearcher combines embedding extraction with nearest-neighbor search for semantic text search.

```mermaid
graph TD
    subgraph "Text Search System"
        Query["Query Text"] --> TextEmbedder["TextEmbedder"]
        TextEmbedder --> Embedding["Query Embedding"]
        
        Embedding --> NearestNeighborSearch["Nearest Neighbor Search"]
        IndexDB["Scann Index (LDB)"] --> NearestNeighborSearch
        NearestNeighborSearch --> SearchResults["Search Results: NearestNeighbors[]"]
        
        subgraph "SearchResult Structure"
            SR["SearchResult"] --> NN["NearestNeighbor[]"]
            NN --> Metadata["metadata: bytearray"]
            NN --> Distance["distance: float"]
        end
    end
```

Sources: [tensorflow_lite_support/python/task/text/text_searcher.py:50-138](), [tensorflow_lite_support/python/task/processor/proto/search_result_pb2.py:27-107]()

Key features:
- Support for embedding models with different architectures (BERT, Universal Sentence Encoder, etc.)
- L2 normalization and quantization options for embeddings
- Integration with ScaNN for efficient nearest-neighbor search
- Support for external index files or embedded index in model metadata
- Configurable number of search results

## Platform Support

Text Tasks are available across multiple platforms with a consistent API:

### Python API

The Python API provides an easy-to-use interface for text processing tasks:

```python
# Text Classification Example
from tensorflow_lite_support.python.task.text import nl_classifier
classifier = nl_classifier.NLClassifier.create_from_file("model.tflite")
results = classifier.classify("Sample text to classify")

# Text Search Example
from tensorflow_lite_support.python.task.text import text_searcher
searcher = text_searcher.TextSearcher.create_from_file("model.tflite", "index.ldb")
results = searcher.search("Query text")
```

Sources: [tensorflow_lite_support/python/task/text/text_searcher.py:64-125]()

### Java/Android API

The Java API provides similar functionality for Android applications:

```java
// Text Classification Example
NLClassifier classifier = NLClassifier.createFromFile(context, "model.tflite");
List<Category> results = classifier.classify("Sample text to classify");
```

Sources: [tensorflow_lite_support/java/src/java/org/tensorflow/lite/task/text/nlclassifier/NLClassifier.java:62-360]()

### C++ and iOS APIs

Core functionality is implemented in C++ and exposed to iOS through Objective-C++ bridges.

Sources: [tensorflow_lite_support/ios/task/text/nlclassifier/Sources/TFLNLClassifier.h:62-85]()

## Text Search Deep Dive

The text search functionality demonstrates the complete pipeline of the Text Tasks system, as it combines embedding extraction with nearest-neighbor search.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TS as "TextSearcher"
    participant TE as "TextEmbedder"
    participant TF as "TFLite Engine"
    participant Index as "ScaNN Index"

    App->>TS: create_from_file(model, index)
    TS->>TE: Initialize embedder
    TS->>Index: Load index data

    App->>TS: search("query text")
    TS->>TE: embed("query text")
    TE->>TF: Preprocess text
    TF->>TE: Generate embedding vector
    TE->>TS: Return embedding
    TS->>Index: Find nearest neighbors
    Index->>TS: Matching entries
    TS->>App: Return SearchResult with NearestNeighbors
```

Sources: [tensorflow_lite_support/python/test/task/text/text_searcher_test.py:114-142](), [tensorflow_lite_support/python/task/text/text_searcher.py:108-125]()

### TextSearcher Options

When creating a TextSearcher, you can configure various aspects of the search behavior:

```python
from tensorflow_lite_support.python.task.core import base_options
from tensorflow_lite_support.python.task.processor.proto import embedding_options_pb2
from tensorflow_lite_support.python.task.processor.proto import search_options_pb2
from tensorflow_lite_support.python.task.text import text_searcher

# Configure options
options = text_searcher.TextSearcherOptions(
    base_options=base_options.BaseOptions(file_name="model.tflite"),
    embedding_options=embedding_options_pb2.EmbeddingOptions(
        l2_normalize=True,
        quantize=False
    ),
    search_options=search_options_pb2.SearchOptions(
        index_file_name="index.ldb",
        max_results=5
    )
)

# Create searcher with options
searcher = text_searcher.TextSearcher.create_from_options(options)
```

Sources: [tensorflow_lite_support/python/task/text/text_searcher.py:31-47](), [tensorflow_lite_support/python/task/processor/proto/search_options_pb2.py:28-85]()

## Text Classification Implementation

The NLClassifier provides a flexible architecture for text classification tasks:

```mermaid
graph TD
    subgraph "NLClassifier Components"
        Options["NLClassifierOptions"] --> Initialize["Initialize()"]
        Initialize --> Preprocessor["RegexPreprocessor"]
        Initialize --> InputConfig["Configure Input Tensor"]
        Initialize --> OutputConfig["Configure Score/Label Tensors"]
        
        ClassifyText["ClassifyText()"] --> Preprocess["Preprocess()"]
        Preprocess --> Inference["TFLite Inference"]
        Inference --> Postprocess["Postprocess()"]
        Postprocess --> BuildResults["BuildResults()"]
        BuildResults --> Categories["Categories"]
    end
```

Sources: [tensorflow_lite_support/cc/task/text/nlclassifier/nl_classifier.cc:73-206]()

## Conclusion

The Text Tasks in TensorFlow Lite Support provide a comprehensive set of APIs for implementing common NLP tasks on various platforms. These APIs handle the complexities of text preprocessing and postprocessing, allowing developers to focus on integrating machine learning capabilities into their applications.

For specific implementations, refer to the following pages:
- [Text Classification](4.1) for details on text classification capabilities
- [Text Embedding & Searching](4.2) for detailed information on embedding and search functionality

By using these text tasks, developers can easily incorporate advanced text understanding capabilities into their applications with minimal expertise in machine learning or natural language processing.

---

