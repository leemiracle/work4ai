<!-- source: DeepWiki mcp.deepwiki.com · repo usefulsensors/moonshine · page 3 ONNX Implementation · fetched 2026-11-25 -->

# ONNX Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [moonshine-onnx/src/model.py](moonshine-onnx/src/model.py)

</details>



This page documents the ONNX implementation of the Moonshine speech-to-text system. The ONNX (Open Neural Network Exchange) implementation is specifically designed for deployment on resource-constrained devices and environments where the full Keras-based models may be impractical. For information about the Keras implementation, see [Core Architecture](#2).

## Purpose and Benefits

The ONNX implementation provides a lightweight, cross-platform solution for running Moonshine models with minimal dependencies. Key benefits include:

- **Reduced resource requirements**: Optimized for devices with limited computational power
- **Cross-platform compatibility**: Runs on a wide range of hardware and operating systems
- **Simplified deployment**: Fewer dependencies compared to the Keras-based implementation
- **Browser compatibility**: Can be used in web applications via ONNX Runtime Web

```mermaid
graph TD
    subgraph "Moonshine Model Options"
        K["Keras Models"]
        O["ONNX Models"]
    end
    
    subgraph "Usage Environments"
        D["Desktop/Server"]
        R["Resource-constrained Devices"]
        W["Web Browsers"]
        M["Mobile Devices"]
    end
    
    K --> D
    O --> D
    O --> R
    O --> W
    O --> M
```

Sources: [README.md:62-121]()

## Model Structure

The Moonshine ONNX implementation consists of two separate ONNX models that work together:

1. **Encoder Model**: Processes audio input to create hidden state representations
2. **Decoder Model**: Generates text tokens from the encoder's hidden states

Both models are packaged and accessible through the `MoonshineOnnxModel` class, which provides a unified interface for transcription.

```mermaid
graph TD
    subgraph "MoonshineOnnxModel Architecture"
        MOM["MoonshineOnnxModel"]
        EM["encoder: ONNX InferenceSession"]
        DM["decoder: ONNX InferenceSession"]
        G["generate() method"]
        
        MOM --> EM
        MOM --> DM
        MOM --> G
        
        EM --> |"processes"| A["Audio Input"]
        DM --> |"generates"| T["Text Tokens"]
        
        subgraph "Model Configuration"
            C1["num_layers"]
            C2["num_key_value_heads"]
            C3["head_dim"]
            C4["decoder_start_token_id = 1"]
            C5["eos_token_id = 2"]
        end
        
        MOM --> C1
        MOM --> C2
        MOM --> C3
        MOM --> C4
        MOM --> C5
    end
```

Sources: [moonshine-onnx/src/model.py:15-47]()

The `MoonshineOnnxModel` class automatically configures itself based on the selected model size:

| Model Type | Layers | Key-Value Heads | Head Dimension |
|------------|--------|-----------------|----------------|
| tiny       | 6      | 8               | 36             |
| base       | 8      | 8               | 52             |

Sources: [moonshine-onnx/src/model.py:34-43]()

## Installation and Setup

To use the Moonshine ONNX implementation, you need to install the `useful-moonshine-onnx` package:

```
pip install useful-moonshine-onnx@git+https://git@github.com/usefulsensors/moonshine.git#subdirectory=moonshine-onnx
```

This package has minimal dependencies, making it suitable for resource-constrained environments. Once installed, you can use it to transcribe audio:

```python
import moonshine_onnx
moonshine_onnx.transcribe("path/to/audio.wav", "moonshine/tiny")
```

Sources: [README.md:113-121](), [README.md:127-131]()

## Inference Process

The inference process in the ONNX implementation follows a sequence of steps orchestrated by the `generate` method:

```mermaid
graph TD
    A["Audio Input [1, num_samples]"] --> E["Encoder Model"]
    E --> H["Hidden States"]
    H --> D["Decoder Model"]
    
    subgraph "Autoregressive Decoding Loop"
        I["Initialize with Start Token (1)"]
        L["Loop until max_len or EOS token"]
        P["Predict Next Token"]
        U["Update Key-Value Cache"]
        
        I --> L
        L --> P
        P --> |"Token != EOS"| U
        U --> L
        P --> |"Token == EOS"| END["End Generation"]
    end
    
    D --> I
    
    END --> R["Return Token Sequence"]
```

Sources: [moonshine-onnx/src/model.py:52-93]()

The inference process takes the following steps:

1. The encoder processes the audio input to produce hidden states
2. The decoder is initialized with a start token (ID = 1)
3. In a loop, the decoder predicts the next token using the encoder's hidden states and previously generated tokens
4. If the end-of-sequence token (ID = 2) is generated or the maximum length is reached, generation stops
5. Key-value caches are maintained for efficient inference

### Key-Value Caching

The ONNX implementation uses key-value caching to speed up the autoregressive decoding process. This approach stores the attention keys and values from previous decoding steps to avoid recomputing them.

```mermaid
graph TD
    subgraph "Key-Value Cache Structure"
        KVC["past_key_values dictionary"]
        
        subgraph "For each layer (0 to num_layers-1)"
            L["Layer i"]
            
            subgraph "For each attention type"
                DK["decoder.key"]
                DV["decoder.value"]
                EK["encoder.key"]
                EV["encoder.value"]
            end
            
            L --> DK
            L --> DV
            L --> EK
            L --> EV
        end
        
        KVC --> L
    end
    
    P["Prediction Step"] --> |"Updates"| KVC
    KVC --> |"Feeds into"| P
```

Sources: [moonshine-onnx/src/model.py:62-69](), [moonshine-onnx/src/model.py:89-91]()

## Model Loading

The ONNX models can be loaded in two ways:

1. **From local files**: Providing a directory containing the encoder and decoder ONNX files
2. **From Hugging Face Hub**: Automatically downloading the models if a model name is provided

```mermaid
flowchart TD
    subgraph "MoonshineOnnxModel Initialization"
        I["__init__(models_dir, model_name, model_precision)"]
        
        C{"models_dir is None?"}
        
        L["Load from Local Files"]
        H["Load from HuggingFace Hub"]
        
        I --> C
        C -->|"No"| L
        C -->|"Yes"| H
        
        L --> S["Create ONNX InferenceSession objects"]
        H --> S
        
        S --> CF["Configure model parameters based on model_name"]
    end
```

Sources: [moonshine-onnx/src/model.py:16-47](), [moonshine-onnx/src/model.py:1-12]()

## Usage Example

Here's a basic example of how to use the ONNX implementation for transcription:

```python
import numpy as np
import moonshine_onnx
from moonshine_onnx.model import MoonshineOnnxModel

# Load the model
model = MoonshineOnnxModel(model_name="moonshine/tiny")

# Load audio (assuming it's a 16kHz mono numpy array)
audio = np.load("audio.npy")  # Shape should be [1, num_samples]

# Generate tokens
tokens = model.generate(audio)

# Convert tokens to text
# (This would typically be done with a tokenizer, but simplified here)
```

For most use cases, the higher-level `moonshine_onnx.transcribe()` function is recommended as it handles audio loading and tokenization.

Sources: [README.md:127-131]()

## Performance Considerations

The ONNX implementation offers several performance advantages:

1. **Adaptive processing time**: Processing time scales with audio length, unlike fixed-chunk approaches
2. **Model size options**: Choose between "tiny" (~190MB) and "base" (~400MB) depending on resource constraints
3. **Key-value caching**: Efficient auto-regressive decoding through caching of previous computation
4. **Cross-platform optimization**: ONNX Runtime applies platform-specific optimizations

For resource-constrained devices like single-board computers (e.g., Raspberry Pi), the ONNX implementation is particularly recommended over the Keras-based alternatives.

Sources: [README.md:43-45]()

## Related Pages

- For information about converting Keras models to ONNX format, see [Model Conversion](#3.2)
- For API documentation of the ONNX implementation, see [ONNX API](#4.2)
- For examples of using the ONNX implementation in demos, see [Demo Applications](#5)

---

