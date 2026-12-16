<!-- source: DeepWiki mcp.deepwiki.com · repo vikhyat/moondream · page 3 Client Libraries · fetched 2026-11-26 -->

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [moondream/torch/hf_moondream.py](moondream/torch/hf_moondream.py)
- [moondream/torch/utils.py](moondream/torch/utils.py)

</details>



This document provides an overview of the client libraries and interfaces available for the Moondream vision language model. These libraries enable developers to integrate Moondream's vision-language capabilities into their applications through standardized interfaces. For detailed information about the underlying model architecture, refer to [Core Architecture](#2).

## Overview

The Moondream system provides client interfaces that wrap the core `MoondreamModel` to integrate with popular machine learning frameworks and deployment patterns:

```mermaid
graph TD
    UserApp["User Application"] --> ClientLibs["Client Libraries"]
    
    ClientLibs --> HfMoondream["HfMoondream"]
    ClientLibs --> Utils["Utility Functions"]
    
    HfMoondream --> HfConfig["HfConfig"]
    HfMoondream --> CoreModel["MoondreamModel"]
    
    HfConfig --> PretrainedConfig["PretrainedConfig"]
    HfMoondream --> PreTrainedModel["PreTrainedModel"]
    
    CoreModel --> EncodeImage["encode_image"]
    CoreModel --> Query["query"]
    CoreModel --> Caption["caption"]
    CoreModel --> Detect["detect"]
    CoreModel --> Point["point"]
    CoreModel --> DetectGaze["detect_gaze"]
    
    Utils --> RemoveOutlierPoints["remove_outlier_points"]
```

Sources: [moondream/torch/hf_moondream.py:1-184](), [moondream/torch/utils.py:1-42]()

## Client Library Components

The Moondream client libraries consist of the following key components:

| Component | Purpose | Integration Target |
|-----------|---------|-------------------|
| `HfMoondream` | Hugging Face compatible wrapper | Transformers ecosystem |
| `HfConfig` | Configuration management | AutoConfig system |
| Utility functions | Point filtering and processing | General purpose |

Sources: [moondream/torch/hf_moondream.py:28-184](), [moondream/torch/utils.py:4-42]()

## Hugging Face Integration Architecture

The `HfMoondream` class provides a Hugging Face Transformers-compatible wrapper around the core `MoondreamModel`:

```mermaid
graph TD
    subgraph "HfMoondream Wrapper"
        HfMoondream["HfMoondream"]
        HfConfig["HfConfig"]
        
        HfMoondream --> SetupCaches["_setup_caches()"]
        HfMoondream --> CoreModel["MoondreamModel"]
        
        HfConfig --> PretrainedConfig["PretrainedConfig"]
        HfMoondream --> PreTrainedModel["PreTrainedModel"]
    end
    
    subgraph "Core Model Interface"
        CoreModel --> EncodeImage["encode_image"]
        CoreModel --> Query["query"]
        CoreModel --> Caption["caption"]
        CoreModel --> Detect["detect"]
        CoreModel --> Point["point"]
        CoreModel --> DetectGaze["detect_gaze"]
    end
    
    subgraph "Backward Compatibility"
        HfMoondream --> Generate["generate()"]
        HfMoondream --> AnswerQuestion["answer_question()"]
        HfMoondream --> BatchAnswer["batch_answer()"]
    end
    
    subgraph "HF Integration"
        HfMoondream --> GetInputEmbeddings["get_input_embeddings()"]
        HfMoondream --> SetInputEmbeddings["set_input_embeddings()"]
        HfMoondream --> InputEmbeds["input_embeds()"]
    end
```

Sources: [moondream/torch/hf_moondream.py:37-184]()

## Configuration System

The `HfConfig` class provides Hugging Face-compatible configuration management:

```mermaid
graph TD
    HfConfig["HfConfig"] --> PretrainedConfig["PretrainedConfig"]
    HfConfig --> AutoClass["_auto_class = 'AutoConfig'"]
    HfConfig --> ModelType["model_type = 'moondream1'"]
    HfConfig --> ConfigDict["config = {}"]
    
    HfMoondream["HfMoondream"] --> HfConfig
    HfMoondream --> AutoModelClass["_auto_class = 'AutoModelForCausalLM'"]
    HfMoondream --> ConfigClass["config_class = HfConfig"]
```

Sources: [moondream/torch/hf_moondream.py:28-44]()

## Core Methods

The `HfMoondream` class exposes the following core methods as properties that automatically handle cache setup:

| Method | Description | Return Type |
|--------|-------------|-------------|
| `encode_image` | Process image for efficient reuse | Encoded image object |
| `query` | Answer questions about images | Model query response |
| `caption` | Generate image descriptions | Model caption response |
| `detect` | Identify and locate objects | Model detection response |
| `point` | Find coordinates of objects | Model pointing response |
| `detect_gaze` | Detect gaze direction | Model gaze detection response |

Sources: [moondream/torch/hf_moondream.py:54-81]()

## Backward Compatibility Methods

The `HfMoondream` class provides several methods for backward compatibility with older API versions:

```mermaid
graph TD
    subgraph "Backward Compatibility Layer"
        Generate["generate()"]
        AnswerQuestion["answer_question()"]
        BatchAnswer["batch_answer()"]
        ExtractQuestion["extract_question()"]
    end
    
    Generate --> ExtractQuestion
    ExtractQuestion --> QueryMethod["model.query()"]
    ExtractQuestion --> GenerateAnswer["model._generate_answer()"]
    
    AnswerQuestion --> QueryMethod
    BatchAnswer --> QueryMethod
    
    QueryMethod --> CoreModel["MoondreamModel"]
    GenerateAnswer --> CoreModel
```

Sources: [moondream/torch/hf_moondream.py:18-141]()

## HfMoondream Usage Flow

The following diagram illustrates the typical usage flow with the `HfMoondream` wrapper:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant HfMoondream as "HfMoondream"
    participant SetupCaches as "_setup_caches()"
    participant CoreModel as "MoondreamModel"
    participant KVCache as "KV Cache"
    
    User->>HfMoondream: Initialize with HfConfig
    HfMoondream->>CoreModel: Create MoondreamModel
    
    User->>HfMoondream: Call encode_image
    HfMoondream->>SetupCaches: Setup caches if needed
    SetupCaches->>CoreModel: model._setup_caches()
    SetupCaches->>KVCache: Initialize KV cache
    HfMoondream->>CoreModel: model.encode_image()
    CoreModel->>HfMoondream: Return encoded image
    HfMoondream->>User: Return encoded image
    
    User->>HfMoondream: Call query/caption/detect
    HfMoondream->>CoreModel: Forward to model method
    CoreModel->>HfMoondream: Return model response
    HfMoondream->>User: Return formatted response
```

Sources: [moondream/torch/hf_moondream.py:41-81]()

## Input Embeddings Integration

The `HfMoondream` class provides methods to integrate with Hugging Face's input embeddings system:

```mermaid
graph TD
    subgraph "Input Embeddings System"
        GetInputEmbeddings["get_input_embeddings()"]
        SetInputEmbeddings["set_input_embeddings()"]
        InputEmbeds["input_embeds()"]
    end
    
    GetInputEmbeddings --> LazyWrapper["Lazy nn.Embedding wrapper"]
    GetInputEmbeddings --> TextWte["model.text.wte"]
    
    SetInputEmbeddings --> UpdateWte["Update model.text.wte"]
    SetInputEmbeddings --> CacheEmbeddings["Cache embeddings reference"]
    
    InputEmbeds --> TokenIds["Convert token IDs"]
    InputEmbeds --> EmbeddingLookup["Embedding lookup"]
    
    LazyWrapper --> NNEmbedding["nn.Embedding.from_pretrained()"]
    TextWte --> NNEmbedding
```

Sources: [moondream/torch/hf_moondream.py:142-183]()

## Utility Functions

The client libraries include utility functions for processing model outputs:

### Point Filtering

The `remove_outlier_points` function provides robust outlier detection for coordinate points:

```mermaid
graph TD
    PointsTuples["points_tuples: List[(x,y)]"] --> RemoveOutlierPoints["remove_outlier_points()"]
    
    RemoveOutlierPoints --> PairwiseDistances["Calculate pairwise distances"]
    PairwiseDistances --> KNearest["Find k nearest neighbors"]
    KNearest --> MedianDistance["Calculate median distance"]
    MedianDistance --> ThresholdFilter["Apply threshold filter"]
    ThresholdFilter --> FilteredPoints["Filtered points"]
    ThresholdFilter --> Mask["Boolean mask"]
    
    RemoveOutlierPoints --> FilteredPoints
    RemoveOutlierPoints --> Mask
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `points_tuples` | `List[(x,y)]` | List of coordinate tuples |
| `k_nearest` | `int` | Number of neighbors to consider (default: 2) |
| `threshold` | `float` | Multiplier for median distance (default: 2.0) |

Sources: [moondream/torch/utils.py:4-42]()

## Integration with Other Libraries

For information about integrating Moondream with Hugging Face Transformers, see [Hugging Face Integration](#3.4).

For details on how to use the ONNX runtime for optimized CPU inference, see [ONNX Integration](#3.3).

For more specific information about using the individual clients, refer to:
- [Python Client](#3.1)
- [Node.js Client](#3.2)

Sources: [clients/python/README.md:174-188]()

---

