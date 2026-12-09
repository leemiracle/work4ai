<!-- source: DeepWiki mcp.deepwiki.com · repo gemelo-ai/vocos · page 5 Advanced Topics · fetched 2026-12-09 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/Bark+Vocos.ipynb](notebooks/Bark+Vocos.ipynb)
- [vocos/experiment.py](vocos/experiment.py)
- [vocos/pretrained.py](vocos/pretrained.py)

</details>



This document covers advanced usage and customization of the Vocos neural vocoder system. It is aimed at users who want to go beyond the basic usage patterns and create custom models or implement conditional generation. For basic usage with pre-trained models, refer to [Using Pre-trained Models](#3).

## Custom Model Creation

Vocos provides flexibility for creating custom neural vocoder models tailored to specific requirements. This section covers how to build custom Vocos models from scratch and modify individual components.

### Understanding the Vocos Architecture

Before creating custom models, it's important to understand the modular architecture of Vocos.

```mermaid
flowchart TD
    subgraph "Vocos Core Components"
        FE["FeatureExtractor"]
        BB["Backbone"]
        H["FourierHead"]
        V["Vocos Class"] --> FE
        V --> BB
        V --> H
    end
    
    subgraph "CustomizableFeatureExtractors"
        FE --> MSF["MelSpectrogramFeatures"]
        FE --> EF["EncodecFeatures"]
        FE --> CF["CustomFeatureExtractor"]
    end
    
    subgraph "CustomizableBackbones"
        BB --> VB["VocosBackbone<br>(ConvNeXt blocks)"]
        BB --> VRNB["VocosResNetBackbone<br>(ResNet blocks)"]
        BB --> CB["CustomBackbone"]
    end
    
    subgraph "CustomizableFourierHeads"
        H --> ISTFT["ISTFTHead"]
        H --> IMDCTS["IMDCTSymExpHead"]
        H --> IMDCTC["IMDCTCosHead"]
        H --> CH["CustomHead"]
    end
```

Sources: [vocos/pretrained.py:33-60]()

### Creating a Custom Vocos Model

There are two primary ways to create custom Vocos models:

#### 1. Using the Vocos Constructor

You can directly instantiate a Vocos model by providing custom implementations of the three core components:

```python
from vocos import Vocos
from vocos.feature_extractors import MelSpectrogramFeatures
from vocos.models import VocosBackbone
from vocos.heads import ISTFTHead

# Create custom components
feature_extractor = MelSpectrogramFeatures(
    sample_rate=24000,
    n_fft=1024,
    hop_length=256,
    n_mels=100
)

backbone = VocosBackbone(
    input_channels=100,
    hidden_channels=512,
    depth=4
)

head = ISTFTHead(
    hidden_channels=512,
    hop_length=256
)

# Instantiate the model
custom_vocos = Vocos(
    feature_extractor=feature_extractor,
    backbone=backbone,
    head=head
)
```

Sources: [vocos/pretrained.py:41-45]()

#### 2. Using the from_hparams Method

For more complex configurations, you can define your model in a YAML configuration file and load it using the `from_hparams` method:

```python
from vocos import Vocos

# Load from configuration file
custom_vocos = Vocos.from_hparams("path/to/config.yaml")
```

The YAML configuration should define the feature extractor, backbone, and head components:

```yaml
feature_extractor:
  class_path: vocos.feature_extractors.MelSpectrogramFeatures
  init_args:
    sample_rate: 24000
    n_fft: 1024
    hop_length: 256
    n_mels: 100

backbone:
  class_path: vocos.models.VocosBackbone
  init_args:
    input_channels: 100
    hidden_channels: 512
    depth: 4

head:
  class_path: vocos.heads.ISTFTHead
  init_args:
    hidden_channels: 512
    hop_length: 256
```

Sources: [vocos/pretrained.py:49-60]()

### Customizing Individual Components

Vocos allows for customization of each of its three main components:

```mermaid
classDiagram
    class FeatureExtractor {
        <<abstract>>
        +forward(audio_input)
    }
    
    class Backbone {
        <<abstract>>
        +forward(features)
    }
    
    class FourierHead {
        <<abstract>>
        +forward(x)
    }
    
    class MelSpectrogramFeatures {
        +mel_spec
        +forward(audio_input)
    }
    
    class EncodecFeatures {
        +encodec
        +codebook_weights
        +bandwidths
        +forward(audio_input, bandwidth_id)
    }
    
    class VocosBackbone {
        +input_proj
        +layers
        +forward(features, bandwidth_id?)
    }
    
    class VocosResNetBackbone {
        +input_proj
        +blocks
        +forward(features)
    }
    
    class ISTFTHead {
        +proj
        +forward(x)
    }
    
    class IMDCTSymExpHead {
        +proj
        +forward(x)
    }
    
    FeatureExtractor <|-- MelSpectrogramFeatures
    FeatureExtractor <|-- EncodecFeatures
    Backbone <|-- VocosBackbone
    Backbone <|-- VocosResNetBackbone
    FourierHead <|-- ISTFTHead
    FourierHead <|-- IMDCTSymExpHead
    
    class CustomFeatureExtractor {
        +forward(audio_input)
    }
    
    class CustomBackbone {
        +forward(features)
    }
    
    class CustomHead {
        +forward(x)
    }
    
    FeatureExtractor <|-- CustomFeatureExtractor
    Backbone <|-- CustomBackbone
    FourierHead <|-- CustomHead
```

To create custom components, you need to extend the base classes and implement the required methods:

1. **Custom Feature Extractor**: Extend `FeatureExtractor` and implement the `forward` method
2. **Custom Backbone**: Extend `Backbone` and implement the `forward` method
3. **Custom Head**: Extend `FourierHead` and implement the `forward` method

Sources: [vocos/pretrained.py:33-45]()

## Conditional Generation

Vocos supports conditional generation, particularly with EnCodec, allowing for quality-bandwidth tradeoffs.

### Understanding Bandwidth Control in EnCodec-based Models

EnCodec-based Vocos models support variable bandwidth settings through a `bandwidth_id` parameter. This parameter selects a specific embedding corresponding to a bandwidth value from the list: `[1.5, 3.0, 6.0, 12.0]` kbps.

```mermaid
flowchart TD
    subgraph "Conditional Generation Flow"
        AT["Audio Tokens"] --> CTF["codes_to_features()"]
        CTF --> F["Features"]
        
        BID["bandwidth_id<br>(0-3)"] --> D["decode()"]
        F --> D
        D --> AW["Audio Waveform"]
    end
    
    subgraph "Bandwidth ID Mapping"
        BID0["bandwidth_id=0"] --- BW0["1.5 kbps"]
        BID1["bandwidth_id=1"] --- BW1["3.0 kbps"]
        BID2["bandwidth_id=2"] --- BW2["6.0 kbps"]
        BID3["bandwidth_id=3"] --- BW3["12.0 kbps"]
    end
```

Sources: [README.md:52-65](), [vocos/pretrained.py:116-143]()

### Using Conditional Generation with Pre-trained Models

To use conditional generation with a pre-trained EnCodec-based Vocos model:

```python
import torch
from vocos import Vocos

# Load pre-trained model
vocos = Vocos.from_pretrained("charactr/vocos-encodec-24khz")

# Generate or load audio tokens
audio_tokens = torch.randint(low=0, high=1024, size=(8, 200))  # 8 codebooks, 200 frames

# Convert tokens to features
features = vocos.codes_to_features(audio_tokens)

# Select bandwidth (0=1.5kbps, 1=3.0kbps, 2=6.0kbps, 3=12.0kbps)
bandwidth_id = torch.tensor([2])  # 6.0 kbps

# Decode features to audio with specified bandwidth
audio = vocos.decode(features, bandwidth_id=bandwidth_id)
```

Sources: [README.md:52-65](), [vocos/pretrained.py:99-114]()

### Training Conditional Models with VocosEncodecExp

For training your own conditional Vocos models, you can use the `VocosEncodecExp` class which extends the base `VocosExp` class with conditional generation capabilities.

```mermaid
classDiagram
    class VocosExp {
        +feature_extractor
        +backbone
        +head
        +multiperioddisc
        +multiresddisc
        +training_step()
        +validation_step()
    }
    
    class VocosEncodecExp {
        +training_step()
        +validation_step()
    }
    
    VocosExp <|-- VocosEncodecExp
    
    note for VocosEncodecExp "Conditional GAN with bandwidth_id"
```

The `VocosEncodecExp` modifies the base experiment in several ways:

1. It uses conditional discriminators that are aware of the bandwidth setting
2. During training, it randomly selects a `bandwidth_id` for each step
3. During validation, it uses a fixed `bandwidth_id` (typically 0, corresponding to the lowest bandwidth)

Sources: [vocos/experiment.py:308-371]()

Example training configuration excerpt for a conditional model:

```yaml
model:
  class_path: vocos.experiment.VocosEncodecExp
  init_args:
    feature_extractor:
      class_path: vocos.feature_extractors.EncodecFeatures
      init_args:
        sample_rate: 24000
    backbone:
      class_path: vocos.models.VocosBackbone
      init_args:
        input_channels: 128
        hidden_channels: 512
        depth: 4
        use_ada_layer_norm: true
    head:
      class_path: vocos.heads.ISTFTHead
      init_args:
        hidden_channels: 512
        hop_length: 320
    sample_rate: 24000
    initial_learning_rate: 0.0002
    num_warmup_steps: 5000
```

Sources: [vocos/experiment.py:308-371]()

## Advanced Integration: Vocos with Bark Text-to-Audio Model

Vocos can be integrated with other audio generation models like Bark, a text-to-audio model developed by Suno AI. This integration allows for improved audio quality in text-to-speech applications.

### Integration Architecture

```mermaid
flowchart TD
    T["Text Input"] --> TS["text_to_semantic()"]
    TS --> ST["Semantic Tokens"]
    ST --> STA["semantic_to_audio_tokens()"]
    STA --> AT["Audio Tokens"]
    
    subgraph "EnCodec Pathway"
        AT --> CD["codec_decode()"]
        CD --> EA["EnCodec Audio"]
    end
    
    subgraph "Vocos Pathway"
        AT --> CTF["vocos.codes_to_features()"]
        BID["bandwidth_id"] --> D["vocos.decode()"]
        CTF --> D
        D --> VA["Vocos Audio"]
    end
```

Sources: [notebooks/Bark+Vocos.ipynb:27-241]()

### Integration Example

The integration involves:

1. Using Bark to generate semantic tokens from text
2. Converting semantic tokens to audio tokens
3. Using Vocos to convert these audio tokens to high-quality audio

Here's a simplified version of the process:

```python
# Generate semantic tokens from text
text_prompt = "So, you've heard about neural vocoding? We've been messing around with this new model called Vocos."
semantic_tokens = text_to_semantic(text_prompt)

# Convert semantic tokens to audio tokens
audio_tokens = semantic_to_audio_tokens(semantic_tokens)

# Convert to torch tensor and move to device
audio_tokens_torch = torch.from_numpy(audio_tokens).to(device)

# Use Vocos to generate audio
features = vocos.codes_to_features(audio_tokens_torch)
vocos_output = vocos.decode(features, bandwidth_id=torch.tensor([2], device=device))
```

The full implementation can be found in the Bark+Vocos notebook, which allows for comparison between EnCodec and Vocos audio quality when using the same audio tokens.

Sources: [notebooks/Bark+Vocos.ipynb:134-235]()

## Performance Optimization

When working with custom Vocos models, consider these performance optimization strategies:

| Optimization | Description | Impact |
|--------------|-------------|--------|
| Inference Mode | Use `@torch.inference_mode()` for inference | Reduces memory usage and improves speed |
| Batch Processing | Process multiple inputs in a single batch | More efficient GPU utilization |
| Mixed Precision | Use FP16 for training and inference | Faster computation with minimal quality loss |
| Device Placement | Keep tensors on the same device | Avoids unnecessary CPU-GPU transfers |
| JIT Compilation | Use torch.jit.script for deployment | Optimizes model execution |

Sources: [vocos/pretrained.py:81-114]()

## Advanced Debugging and Visualization

For debugging custom Vocos models, you can visualize intermediate outputs:

```python
# Extract and visualize features
with torch.no_grad():
    features = custom_vocos.feature_extractor(audio_input)
    backbone_output = custom_vocos.backbone(features)
    
    # Plot spectrograms
    import matplotlib.pyplot as plt
    plt.figure(figsize=(10, 4))
    plt.imshow(features[0].cpu().numpy(), aspect='auto', origin='lower')
    plt.title("Feature Extractor Output")
    plt.show()
```

The training pipeline in `VocosExp` includes built-in visualization tools that log spectrograms and audio samples to TensorBoard during training.

Sources: [vocos/experiment.py:164-186]()

---

