# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [encodec/__init__.py](encodec/__init__.py)

</details>



EnCodec is a high-fidelity neural audio codec developed by Meta Research that provides state-of-the-art audio compression through deep learning techniques. This page introduces the EnCodec repository's purpose, key features, architecture, and capabilities.

For installation instructions, see [Installation](#1.1). For licensing information, see [License and Contributing](#1.2).

## What is EnCodec?

EnCodec is a neural audio compression system that achieves high-quality audio at low bitrates, as presented in the paper "High Fidelity Neural Audio Compression." The system uses a neural network architecture combining convolutional and LSTM layers with a novel quantization approach to compress audio with minimal perceptual quality loss.

```mermaid
graph TD
    A["Audio Input"] --> B["EnCodec Neural Audio Codec"]
    B --> C["Encoder Network"]
    C --> D["Residual Vector Quantization (RVQ)"]
    D --> E["Decoder Network"]
    E --> F["Audio Output"]
    G["MS-STFT Discriminator"] --> B
    H["Balancer"] --> B
    I["Optional Language Model"] -.-> D
```

Sources: [README.md:1-15](), [README.md:15-22]()

## Key Features and Capabilities

EnCodec provides two specialized models for different audio types:

1. **24 kHz Causal Model**:
   - Operates on monophonic audio
   - Trained on a variety of audio data
   - Supports compression rates: 1.5, 3, 6, 12, or 24 kbps

2. **48 kHz Non-causal Model**:
   - Operates on stereophonic audio
   - Trained specifically on music data
   - Supports compression rates: 3, 6, 12, or 24 kbps

Both models can utilize a pre-trained language model to further compress the representation by up to 40% without additional quality loss.

The system also features novel components:
- **MS-STFT discriminator** - Located in [encodec/msstftd.py]()
- **Balancer** - Located in [encodec/balancer.py]()

Sources: [README.md:5-15](), [README.md:15]()

## System Architecture and Audio Processing Flow

EnCodec processes audio through a series of steps, with the compression level determining how many codebooks are used in the quantization process:

```mermaid
flowchart LR
    A["Audio Input"] --> B{"Model Selection"}
    B -->|"24kHz Mono"| C["Causal Model"]
    B -->|"48kHz Stereo"| D["Non-causal Model"]
    
    C --> E["Convolutional+LSTM Encoder"]
    D --> E
    
    E --> F["Residual Vector Quantization"]
    
    subgraph "Bandwidth Selection"
        F --> G["1.5 kbps (2 Codebooks)"]
        F --> H["3 kbps (4 Codebooks)"]
        F --> I["6 kbps (8 Codebooks)"]
        F --> J["12 kbps (16 Codebooks)"]
        F --> K["24 kbps (32 Codebooks)"]
    end
    
    F --> L["Convolutional+LSTM Decoder"]
    L --> M["Audio Output"]
    
    N["Optional Language Model"] -.-> F
    
    F --> O["Discrete Codes"]
    O --> P["Storage/Transmission"]
    P --> L
```

The 48 kHz model processes audio in chunks of 1 second with 1% overlap, while the 24 kHz model processes the entire audio stream at once.

Sources: [README.md:5-13](), [README.md:182-188]()

## Usage Interfaces

EnCodec provides three primary interfaces for users:

```mermaid
graph TD
    A["Users"] --> B["EnCodec Interfaces"]
    
    B --> C["Command Line Interface"]
    B --> D["Python API"]
    B --> E["Hugging Face Transformers"]
    
    C --> F["encodec command"]
    D --> G["encodec.compress()"]
    D --> H["encodec.decompress()"]
    E --> I["EncodecModel.from_pretrained()"]
    
    F --> J["EncodecModel"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Core Processing"]
```

Sources: [README.md:100-111](), [README.md:36-43]()

### Command Line Interface

The basic usage patterns are:
- Compression: `encodec [-b BANDWIDTH] [-f] [--hq] [--lm] INPUT [OUTPUT]`
- Decompression: `encodec [-f] [-r] ENCODEC_FILE [OUTPUT_WAV]`
- Combined: `encodec [-r] [-b BANDWIDTH] [-f] [--hq] [--lm] INPUT OUTPUT_WAV`

Sources: [README.md:121-152]()

### Python API

EnCodec can be used programmatically through its Python API:

```python
from encodec import EncodecModel
from encodec.utils import convert_audio
import torchaudio
import torch

# Load model and set bandwidth
model = EncodecModel.encodec_model_24khz()
model.set_target_bandwidth(6.0)  # 6 kbps = 8 codebooks

# Process audio
wav, sr = torchaudio.load("audio_file.wav")
wav = convert_audio(wav, sr, model.sample_rate, model.channels)
wav = wav.unsqueeze(0)

# Extract discrete codes
with torch.no_grad():
    encoded_frames = model.encode(wav)
codes = torch.cat([encoded[0] for encoded in encoded_frames], dim=-1)  # [B, n_q, T]
```

Sources: [README.md:156-183](), [encodec/__init__.py:10-13]()

### Hugging Face Integration

EnCodec has been integrated with the Hugging Face Transformers library, allowing seamless use within that ecosystem:

```python
from transformers import EncodecModel, AutoProcessor
from datasets import load_dataset, Audio

# Load model and processor
model = EncodecModel.from_pretrained("facebook/encodec_24khz")
processor = AutoProcessor.from_pretrained("facebook/encodec_24khz")

# Process audio
audio_sample = audio_dataset[0]["audio"]["array"]
inputs = processor(raw_audio=audio_sample, sampling_rate=processor.sampling_rate, return_tensors="pt")

# Encode and decode
encoder_outputs = model.encode(inputs["input_values"], inputs["padding_mask"])
audio_values = model.decode(encoder_outputs.audio_codes, encoder_outputs.audio_scales, inputs["padding_mask"])[0]
```

Sources: [README.md:36-81]()

## Package Organization

EnCodec is organized into several modules, each responsible for specific functionalities:

```mermaid
graph TD
    A["encodec Package"] --> B["Core Components"]
    A --> C["Utilities"]
    A --> D["Interfaces"]
    
    B --> E["encodec.model - Main model implementation"]
    B --> F["encodec.modules - Neural network components"]
    B --> G["encodec.quantization - RVQ implementation"]
    B --> H["encodec.msstftd - MS-STFT discriminator"]
    B --> I["encodec.balancer - Training stability"]
    
    D --> J["encodec.__init__ - Public API"]
    D --> K["encodec.compress - Compression API"]
    
    C --> L["encodec.utils - Audio processing"]
    C --> M["encodec.distrib - Distributed training"]
```

For more detailed information about components, see [System Architecture](#2), [Models](#2.1), and [Compression Algorithm](#2.2).

Sources: [encodec/__init__.py:8-13](), [README.md:215-216]()

## Model Storage and Management

EnCodec models are automatically downloaded on first use through PyTorch Hub. The models are stored in the default PyTorch Hub directory, which can be customized according to PyTorch's documentation.

Sources: [README.md:113-117]()

For a comprehensive guide on using EnCodec, see [Usage Guide](#3), which includes detailed instructions for the command-line interface, Python API, and Hugging Face integration.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page details how to install the EnCodec neural audio codec on your system. EnCodec requires specific dependencies and system requirements to function properly. For general information about EnCodec and its capabilities, see [Overview](#1).

## System Requirements

EnCodec has the following requirements:

- Python 3.8 or higher
- PyTorch 1.11.0 or newer
- Compatible operating system (see platform support below)

```mermaid
flowchart TD
    A["System Requirements"] --> B["Python 3.8+"]
    A --> C["PyTorch 1.11.0+"]
    A --> D["Operating System Support"]
    D --> E["Mac OS X (official)"]
    D --> F["Linux (official)"]
    D --> G["Windows (limited)"]
    D -.- H["iOS/Android/ARM (unsupported)"]
    
    style H stroke-dasharray: 5 5
```

Sources: [README.md:88-98]()

## Standard Installation Methods

There are several ways to install EnCodec, depending on your needs:

### Stable Release

For most users, installing the latest stable release from PyPI is recommended:

```
pip install -U encodec
```

### Bleeding Edge Version

If you need the latest features and fixes not yet available in a stable release:

```
pip install -U git+https://git@github.com/facebookresearch/encodec#egg=encodec
```

### Local Installation

If you've cloned the repository locally:

```
pip install .
```

```mermaid
flowchart LR
    A["Installation Methods"] --> B["Stable Release"]
    A --> C["Bleeding Edge"]
    A --> D["Local Installation"]
    
    B --> E["pip install -U encodec"]
    C --> F["pip install -U git+https://git@github.com/facebookresearch/encodec#egg=encodec"]
    D --> G["pip install ."]
    
    H["Package Dependencies"] --> I["Core Dependencies"]
    I --> J["numpy"]
    I --> K["torch"]
    I --> L["torchaudio"]
    I --> M["einops"]
```

Sources: [README.md:88-96](), [setup.py:47-50]()

## Platform-Specific Notes

EnCodec's platform support varies by operating system:

- **Mac OS X**: Fully supported. Users with Apple Silicon (M1/M2) Macs may need to have XCode installed.
- **Linux**: Fully supported on recent mainstream distributions.
- **Windows**: Limited support. The team will try to help but cannot guarantee full functionality.
- **iOS/Android/ARM devices**: Not officially supported.

Sources: [README.md:98-98]()

## Dependencies

EnCodec requires the following Python packages, which will be automatically installed:

| Package | Purpose |
|---------|---------|
| numpy | Numerical computing |
| torch | Deep learning framework |
| torchaudio | Audio processing utilities |
| einops | Tensor operations |

These dependencies connect to EnCodec components as follows:

```mermaid
graph TD
    A["EnCodec Package"] --> B["Core Components"]
    
    subgraph "Dependencies"
        C["torch"] --> D["Model Implementation"]
        E["torchaudio"] --> F["Audio Processing"]
        G["numpy"] --> H["Numerical Operations"]
        I["einops"] --> J["Tensor Reshaping"]
    end
    
    D --> K["encodec.model.EncodecModel"]
    F --> L["encodec.utils.convert_audio"]
    H --> M["encodec.quantization.core"]
    J --> N["encodec.modules.seanet"]
```

Sources: [setup.py:47-50]()

## Development Installation

If you're planning to contribute to EnCodec or modify the code:

```
pip install -e '.[dev]'
```

This installs EnCodec in development mode (changes to source files take effect immediately) along with additional dependencies for development:

| Package | Purpose |
|---------|---------|
| flake8 | Code linting |
| mypy | Static type checking |
| pdoc3 | Documentation generation |

To run the tests after installation:

```
make tests
```

Sources: [README.md:189-201](), [setup.py:47-49]()

## Model Storage

When you first use EnCodec, the pre-trained models will be automatically downloaded using Torch Hub. By default, these models are stored in a cache directory managed by PyTorch.

To customize the storage location or for more information on model storage, refer to the [PyTorch Hub documentation](https://pytorch.org/docs/stable/hub.html#where-are-my-downloaded-models-saved).

Sources: [README.md:113-117]()

## Hugging Face Transformers Integration

EnCodec is integrated with the Hugging Face Transformers library. To use this integration:

```
pip install -U datasets
pip install git+https://github.com/huggingface/transformers.git@main
```

With this installation, you can use EnCodec through the Transformers API, which provides additional functionality and integration with other Hugging Face tools.

Sources: [README.md:36-49]()

## Troubleshooting

Common installation issues:

1. **Out of memory errors with long audio files**: EnCodec processes entire files at once, which can lead to high memory usage. Current versions do not support processing in chunks for long files.

2. **DistributedDataParallel compatibility**: Instead of using PyTorch's DistributedDataParallel, use the utilities in `encodec.distrib`, particularly `encodec.distrib.sync_buffer` and `encodec.distrib.sync_grad`.

Sources: [README.md:205-215]()

---

# Page: License and Contributing

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides detailed information about the licensing terms of the EnCodec project and guidelines for contributing to its development. For information about installing and using EnCodec, see [Installation](#1.1) and [Usage Guide](#3).

## License Information

EnCodec is released under the MIT License, which is a permissive open-source license that allows for significant freedom in using and modifying the software.

```mermaid
flowchart TD
    A["EnCodec Project"] --> B["MIT License"]
    B --> C["Rights Granted"]
    B --> D["Conditions"]
    B --> E["Limitations"]
    
    C --> C1["Use"]
    C --> C2["Copy"]
    C --> C3["Modify"]
    C --> C4["Merge"]
    C --> C5["Publish"]
    C --> C6["Distribute"]
    C --> C7["Sublicense"]
    C --> C8["Sell"]
    
    D --> D1["License and Copyright Notice<br>Must Be Included"]
    
    E --> E1["No Warranty"]
    E --> E2["No Liability"]
```

### Key License Terms

The MIT License provides the following rights and limitations:

| Rights Granted | Conditions | Limitations |
|----------------|------------|-------------|
| Use commercially | Include the original license and copyright notice | No warranty provided |
| Modify the code | | No liability assumed |
| Distribute the code | | |
| Use privately | | |
| Sublicense | | |

The copyright is held by Meta Platforms, Inc. and affiliates. The complete license text can be found in the LICENSE file in the repository root.

Sources: [LICENSE:1-21]()

## Contributing to EnCodec

EnCodec is the implementation of a research paper, and as such, the maintainers have specific guidelines for accepting contributions.

```mermaid
flowchart LR
    A["Contributor"] --> B{"Type of<br>Contribution?"}
    B -->|"Bug Fix"| C["Create Fork"]
    B -->|"New Feature"| D["Limited Acceptance"]
    
    C --> E["Create Branch"]
    E --> F["Make Changes"]
    F --> G["Add Tests"]
    G --> H["Update Documentation"]
    H --> I["Ensure Tests Pass"]
    I --> J["Complete CLA"]
    J --> K["Submit Pull Request"]
    
    K --> L["Meta Review Process"]
    L --> M{"Approved?"}
    M -->|"Yes"| N["Merged to Main"]
    M -->|"No"| O["Feedback Provided"]
    O --> F
```

### Contribution Focus

The project maintainers have stated that they:
- Welcome pull requests for bug fixes
- Have limited acceptance of pull requests for new features

### Pull Request Process

If you're interested in contributing to EnCodec, follow these steps:

1. Fork the repository and create your branch from `main`
2. Add tests for any code you've added
3. Update documentation if you've changed APIs
4. Ensure the test suite passes
5. Make sure your code follows the project's style guidelines
6. Complete the Contributor License Agreement (CLA)

### Contributor License Agreement

Before your contribution can be accepted, you must complete Meta's Contributor License Agreement (CLA). This is a one-time process that applies to all of Meta's open source projects. The CLA can be completed at: https://code.facebook.com/cla

Sources: [CONTRIBUTING.md:1-33]()

## Reporting Issues

```mermaid
flowchart TD
    A["Discover an Issue"] --> B{"Issue Type?"}
    B -->|"Bug or Feature Request"| C["GitHub Issues"]
    B -->|"Security Vulnerability"| D["Meta Whitehat Program"]
    
    C --> E["Create New Issue"]
    E --> F["Provide Clear Description"]
    F --> G["Include Reproduction Steps"]
    G --> H["Maintainers Review"]
    
    D --> I["Report via<br>Whitehat Program"]
    I --> J["Meta Security Team<br>Handling"]
```

### GitHub Issues

For bugs and general issues:
- Use GitHub issues to report public bugs
- Ensure your description is clear
- Provide sufficient instructions to reproduce the issue

### Security Vulnerabilities

For security bugs:
- Do not file a public issue
- Use Meta's [bounty program](https://www.facebook.com/whitehat/) for safe disclosure
- Follow the process outlined on their page

Sources: [CONTRIBUTING.md:23-29]()

## Code of Conduct

EnCodec follows a Code of Conduct adapted from the Contributor Covenant to ensure a positive environment for all participants.

### Community Standards

The project is committed to providing a harassment-free experience for everyone, regardless of personal characteristics or background. The Code of Conduct outlines:

| Expected Behaviors | Unacceptable Behaviors | Enforcement |
|--------------------|------------------------|-------------|
| Using welcoming language | Sexualized language or imagery | Report to: opensource-conduct@fb.com |
| Respecting different viewpoints | Trolling or derogatory comments | All reports are investigated |
| Accepting constructive criticism | Harassment | Confidentiality is maintained |
| Focusing on community benefit | Publishing others' private information | |
| Showing empathy | Other inappropriate conduct | |

### Scope

The Code of Conduct applies:
- Within all project spaces
- When representing the project in public spaces
- Outside project spaces when behavior may impact the project

Sources: [CODE_OF_CONDUCT.md:1-80]()

## License and Your Contributions

By contributing to EnCodec, you agree that your contributions will be licensed under the same MIT License that covers the project. This ensures that your code can be freely used, modified, and distributed under the same terms as the rest of the project.

Sources: [CONTRIBUTING.md:31-33](), [LICENSE:1-21]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [architecture.png](architecture.png)
- [encodec/__init__.py](encodec/__init__.py)

</details>



This document describes the overall architecture of the EnCodec neural audio codec, explaining its encoder-decoder structure, quantization approach, and the relationships between components. For information about specific models and their capabilities, see [Models](#2.1). For details on the compression algorithm, see [Compression Algorithm](#2.2).

EnCodec is a high-fidelity neural audio codec designed to compress and decompress audio at various bandwidth settings while maintaining excellent audio quality. The system uses neural networks to transform audio into a compact, discrete representation that can be efficiently stored or transmitted.

## High-Level Architecture

The EnCodec system consists of several core components that work together to provide high-quality audio compression and decompression capabilities.

```mermaid
flowchart TD
    A["Audio Input"] --> B["EncodecModel"]
    
    subgraph "EncodecModel"
        B --> C["Encoder (ConvolutionalLSTM)"]
        C --> D["Residual Vector Quantization (RVQ)"]
        D --> E["Decoder (ConvolutionalLSTM)"]
        F["MS-STFT Discriminator"] -.-> E
        G["Balancer"] -.-> F
    end
    
    B --> H["Audio Output"]
    
    I["Bandwidth Selection"] --> D
    J["Optional Language Model"] -.-> D
```

EnCodec's architecture follows an encoder-quantizer-decoder pattern, with additional components for quality enhancement during training. The system operates on raw audio waveforms and produces compressed audio at various bitrates.

Sources: [README.md:16-22](), [encodec/__init__.py:8-13]()

## Core Components

### Encoder-Decoder Framework

EnCodec uses a neural encoder-decoder framework to process audio signals:

```mermaid
flowchart LR
    A["Raw Audio Waveform"] --> B["Encoder Network"]
    B --> C["Latent Representation"]
    C --> D["RVQ Quantization"]
    D --> E["Quantized Representation"]
    E --> F["Decoder Network"]
    F --> G["Reconstructed Audio"]
```

1. **Encoder**: Transforms the raw audio waveform into a continuous latent representation using convolutional and LSTM layers
2. **Residual Vector Quantization (RVQ)**: Converts the continuous representation into a discrete form by mapping to codebook entries
3. **Decoder**: Reconstructs the audio from the quantized representation using an architecture mirroring the encoder

This structure allows for efficient compression while preserving audio quality through neural reconstruction.

Sources: [README.md:16-22](), [README.md:166-168]()

### Residual Vector Quantization (RVQ)

The RVQ component is central to EnCodec's compression capability:

```mermaid
flowchart TD
    A["Encoder Output"] --> B["RVQ Layer"]
    
    subgraph "Residual Vector Quantization"
        B --> C["Codebook Selection"]
        C --> D{"Bandwidth Target"}
        D -->|"1.5 kbps"| E["2 Codebooks"]
        D -->|"3 kbps"| F["4 Codebooks"]
        D -->|"6 kbps"| G["8 Codebooks"]
        D -->|"12 kbps"| H["16 Codebooks"]
        D -->|"24 kbps"| I["32 Codebooks"]
    end
    
    B --> J["Quantized Codes"]
    J --> K["Decoder Input"]
```

RVQ works by iteratively quantizing the latent representation and its residuals:
1. The latent vector is quantized using the first codebook
2. The quantization error (residual) is calculated
3. The residual is quantized using the next codebook
4. This process repeats for the number of codebooks determined by the target bandwidth

The number of codebooks used directly impacts the compression rate and audio quality:
- 1.5 kbps: 2 codebooks
- 3 kbps: 4 codebooks
- 6 kbps: 8 codebooks
- 12 kbps: 16 codebooks
- 24 kbps: 32 codebooks

Note that for the 48 kHz model, the number of codebooks is halved compared to the 24 kHz model due to the doubled frame rate.

Sources: [README.md:6-13](), [README.md:166-172]()

### MS-STFT Discriminator

The MS-STFT (Multi-Scale Short-Time Fourier Transform) discriminator is a quality enhancement component used during training:

```mermaid
flowchart LR
    A["Reconstructed Audio"] --> B["MS-STFT Discriminator"]
    C["Original Audio"] --> B
    B --> D["Spectral Loss"]
    D --> E["Model Training"]
```

This discriminator evaluates the spectral characteristics of the reconstructed audio against the original, helping the model learn to preserve important perceptual audio features.

Sources: [README.md:15]()

### Balancer

The balancer component improves training stability by managing the balance between different training objectives:

```mermaid
flowchart TD
    A["Training Objectives"] --> B["Balancer"]
    B --> C["Weighted Loss"]
    C --> D["Model Update"]
```

The balancer dynamically adjusts the weights of different loss components during training to ensure stable convergence and optimal audio quality.

Sources: [README.md:15]()

## Model Variants

EnCodec provides two pre-trained model variants:

```mermaid
flowchart TD
    A["EnCodec Models"] --> B["24kHz Causal Model"]
    A --> C["48kHz Non-causal Model"]
    
    B --> D["Mono Audio"]
    B --> E["Full Signal Processing"]
    B --> F["Supports 1.5-24 kbps"]
    
    C --> G["Stereo Audio"]
    C --> H["1s Chunks with 1% Overlap"]
    C --> I["Supports 3-24 kbps"]
```

1. **24kHz Causal Model**:
   - Processes monophonic audio at 24 kHz
   - Uses a causal architecture suitable for real-time applications
   - Supports all bandwidth targets (1.5, 3, 6, 12, 24 kbps)

2. **48kHz Non-causal Model**:
   - Processes stereophonic audio at 48 kHz
   - Uses a non-causal architecture (looks at future frames)
   - Processes audio in 1-second chunks with 1% overlap
   - Supports 3, 6, 12, and 24 kbps
   - Includes audio scale normalization

The choice between models depends on the audio quality requirements, stereo vs. mono needs, and latency constraints of the application.

Sources: [README.md:6-13](), [README.md:186-188]()

## Audio Processing Flow

### Compression Flow

The audio compression process in EnCodec follows these steps:

```mermaid
flowchart LR
    A["Input Audio"] --> B["Audio Preprocessing"]
    B --> C["EncodecModel.encode()"]
    C --> D["RVQ Quantization"]
    D --> E["Discrete Codes"]
    
    F["Target Bandwidth"] --> D
    
    subgraph "Optional"
        G["Language Model"] --> H["Entropy Coding"]
        E --> H
        H --> I["Compressed File"]
    end
    
    E --> J["Storage/Transmission"]
```

1. Audio is preprocessed (resampled, channel conversion if needed)
2. The encoder transforms the audio into a latent representation
3. RVQ quantizes the representation based on the target bandwidth
4. The resulting discrete codes can be stored or transmitted
5. Optionally, a language model with entropy coding can further compress the representation

Sources: [README.md:100-112](), [README.md:119-135]()

### Decompression Flow

The decompression process reverses the compression steps:

```mermaid
flowchart LR
    A["Compressed Codes"] --> B["Entropy Decoding (Optional)"]
    B --> C["EncodecModel.decode()"]
    C --> D["Decoder Network"]
    D --> E["Reconstructed Audio"]
```

1. If entropy coding was used, the compressed data is first decoded
2. The discrete codes are fed to the decoder
3. The decoder reconstructs the audio waveform
4. The output is the reconstructed audio at the original sample rate and channel configuration

Sources: [README.md:137-144](), [README.md:146-152]()

## Code Organization

The EnCodec package is organized into several modules:

```mermaid
graph TD
    A["encodec Package"] --> B["encodec.model"]
    A --> C["encodec.modules"]
    A --> D["encodec.quantization"]
    A --> E["encodec.msstftd"]
    A --> F["encodec.balancer"]
    A --> G["encodec.compress"]
    
    B --> H["EncodecModel class"]
    C --> I["Neural Network Modules"]
    D --> J["RVQ Implementation"]
    E --> K["MS-STFT Discriminator"]
    F --> L["Balancer Implementation"]
    G --> M["compress/decompress functions"]
```

Key modules and their roles:
- `encodec.model`: Contains the main `EncodecModel` class that implements the neural codec
- `encodec.modules`: Neural network modules used in the encoder and decoder
- `encodec.quantization`: Implementation of the Residual Vector Quantization
- `encodec.msstftd`: The MS-STFT discriminator for quality enhancement
- `encodec.balancer`: The balancer component for training stability
- `encodec.compress`: High-level functions for compressing and decompressing audio

This modular organization allows for easy experimentation and improvement of individual components while maintaining the overall system architecture.

Sources: [encodec/__init__.py:8-13](), [README.md:156-183]()

## Integration Points

EnCodec provides multiple interfaces for different use cases:

```mermaid
flowchart TD
    A["EnCodec System"] --> B["Command Line Interface"]
    A --> C["Python API"]
    A --> D["Hugging Face Transformers"]
    
    B --> E["encodec command"]
    C --> F["compress() and decompress()"]
    C --> G["EncodecModel class"]
    D --> H["EncodecModel.from_pretrained()"]
```

1. **Command Line Interface**: Provides a simple way to compress and decompress audio files
2. **Python API**: Offers programmatic access to EnCodec's functionality
3. **Hugging Face Transformers**: Enables integration with the Hugging Face ecosystem

These interfaces make EnCodec accessible to various user groups, from command-line users to machine learning researchers.

Sources: [README.md:100-112](), [README.md:36-80]()

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [encodec/__init__.py](encodec/__init__.py)
- [thumbnail.png](thumbnail.png)

</details>



This page describes the two pre-trained neural audio codec models provided by EnCodec: the 24kHz causal model and the 48kHz non-causal model. These models are the core components of the EnCodec system that perform audio compression and decompression. For details about the compression algorithm used by these models, see [Compression Algorithm](#2.2).

## Model Overview

EnCodec provides two specialized models optimized for different audio content:

1. **24kHz Causal Model**: Operates on monophonic (single-channel) audio at 24kHz sampling rate, trained on a variety of audio data.
   - Causal architecture (only depends on past frames)
   - Supports bandwidths: 1.5, 3, 6, 12, and 24 kbps
   - Suitable for general-purpose audio compression
   
2. **48kHz Non-causal Model**: Operates on stereophonic (two-channel) audio at 48kHz sampling rate, trained on music-only data.
   - Non-causal architecture (depends on both past and future frames)
   - Supports bandwidths: 3, 6, 12, and 24 kbps
   - Optimized for high-fidelity music compression

Both models share the same fundamental architecture but differ in their parameters, sample rates, and processing methods.

Sources: [README.md:6-13]()

## Model Architecture

Both EnCodec models follow the encoder-decoder architecture with a quantization layer in between:

```mermaid
flowchart LR
    subgraph "EnCodec Model Architecture"
        A["Audio Input"] --> B["Encoder Network"]
        B --> C["Residual Vector Quantization (RVQ)"]
        C --> D["Decoder Network"]
        D --> E["Audio Output"]
        F["Target Bandwidth Setting"] --> |"Controls number of codebooks"| C
    end
```

The architecture consists of three main components:

1. **Encoder Network**: A convolutional and LSTM-based network that transforms the raw audio waveform into a compressed latent representation.
2. **Residual Vector Quantization (RVQ)**: Quantizes the continuous latent representation into discrete codes that can be efficiently stored or transmitted.
3. **Decoder Network**: A convolutional and LSTM-based network that reconstructs the audio waveform from the quantized representation.

Source: [encodec/model.py]()

### Code Implementation Structure

```mermaid
classDiagram
    class EncodecModel {
        +__init__(encoder, decoder, quantizer, ...)
        +encode(x)
        +decode(codes, scale)
        +forward(x)
        +set_target_bandwidth(bandwidth)
        +encodec_model_24khz()
        +encodec_model_48khz()
    }
    
    class SEANetEncoder {
        +forward(x)
    }
    
    class SEANetDecoder {
        +forward(z)
    }
    
    class ResidualVectorQuantizer {
        +encode(x)
        +decode(indices)
        +forward(x)
    }
    
    EncodecModel --> SEANetEncoder: uses
    EncodecModel --> SEANetDecoder: uses
    EncodecModel --> ResidualVectorQuantizer: uses
```

Sources: [encodec/model.py](), [encodec/modules/seanet.py](), [encodec/quantization/__init__.py]()

## 24kHz Causal Model

The 24kHz model is designed for monophonic audio at a 24kHz sampling rate. It uses a causal configuration, meaning it only relies on past audio frames for encoding and decoding.

### Key Characteristics:

- **Input**: Single-channel (mono) audio at 24kHz sampling rate
- **Processing**: Processes the entire audio sequence at once
- **Causality**: Uses only past information (causal)
- **Bandwidth Support**: 1.5, 3, 6, 12, and 24 kbps
- **Codebook Usage**:
  - 1.5 kbps: 2 codebooks
  - 3 kbps: 4 codebooks
  - 6 kbps: 8 codebooks
  - 12 kbps: 16 codebooks
  - 24 kbps: 32 codebooks

### Usage:

The 24kHz model can be instantiated using the static factory method:

```python
from encodec import EncodecModel
model = EncodecModel.encodec_model_24khz()
model.set_target_bandwidth(6.0)  # Set to 6 kbps
```

Sources: [README.md:165-172]()

## 48kHz Non-causal Model

The 48kHz model is optimized for stereophonic audio at a 48kHz sampling rate. It employs a non-causal configuration, which means it uses both past and future audio frames for encoding and decoding.

### Key Characteristics:

- **Input**: Two-channel (stereo) audio at 48kHz sampling rate
- **Processing**: Processes audio in chunks of 1 second with 1% overlap
- **Causality**: Uses both past and future information (non-causal)
- **Bandwidth Support**: 3, 6, 12, and 24 kbps
- **Codebook Usage**:
  - 3 kbps: 2 codebooks
  - 6 kbps: 4 codebooks
  - 12 kbps: 8 codebooks
  - 24 kbps: 16 codebooks
- **Audio Scales**: Normalizes audio to have unit scale and returns scale information

### Chunk Processing:

```mermaid
flowchart TB
    subgraph "48kHz Model Chunk Processing"
        A["Stereo Audio Input"] --> B["Split into 1s Chunks with 1% Overlap"]
        B --> C["Normalize Each Chunk"]
        C --> D["Process Each Chunk"]
        D --> E["Encoded Frames (Codes + Scales)"]
        E --> F["Reconstruction with Scale Application"]
        F --> G["Overlap-Add for Seamless Output"]
        G --> H["Stereo Audio Output"]
    end
```

### Usage:

The 48kHz model can be instantiated using the static factory method:

```python
from encodec import EncodecModel
model = EncodecModel.encodec_model_48khz()
model.set_target_bandwidth(6.0)  # Set to 6 kbps
```

Sources: [README.md:185-188]()

## Bandwidth and Codebook Configuration

The number of codebooks used in the Residual Vector Quantization (RVQ) directly affects the compression rate and audio quality. Higher bandwidth settings use more codebooks for better quality at the cost of larger file sizes.

### Bandwidth-Codebook Relationship:

```mermaid
flowchart LR
    subgraph "Bandwidth Setting Controls Codebook Usage"
        A["Target Bandwidth"] --> B{"Model Type"}
        B -->|"24kHz Model"| C["Codebook Selection"]
        B -->|"48kHz Model"| D["Codebook Selection"]
        
        C -->|"1.5 kbps"| E["2 Codebooks"]
        C -->|"3 kbps"| F["4 Codebooks"]
        C -->|"6 kbps"| G["8 Codebooks"]
        C -->|"12 kbps"| H["16 Codebooks"]
        C -->|"24 kbps"| I["32 Codebooks"]
        
        D -->|"3 kbps"| J["2 Codebooks"]
        D -->|"6 kbps"| K["4 Codebooks"]
        D -->|"12 kbps"| L["8 Codebooks"]
        D -->|"24 kbps"| M["16 Codebooks"]
    end
```

The 48kHz model uses half the number of codebooks compared to the 24kHz model for the same bandwidth setting because its frame rate is twice as high.

### Setting the Bandwidth:

The target bandwidth can be set using the `set_target_bandwidth` method:

```python
model.set_target_bandwidth(bandwidth)  # bandwidth in kbps
```

Sources: [README.md:169-172]()

## Model Loading and Storage

EnCodec models are automatically downloaded on first use via Torch Hub. The models are stored in the Torch Hub cache directory.

### Loading Pre-trained Models:

```python
# Load 24kHz model
model_24k = EncodecModel.encodec_model_24khz()

# Load 48kHz model
model_48k = EncodecModel.encodec_model_48khz()
```

### Hugging Face Integration:

EnCodec models are also available through Hugging Face Transformers:

```python
from transformers import EncodecModel
model = EncodecModel.from_pretrained("facebook/encodec_24khz")
```

Sources: [README.md:114-117](), [README.md:36-43]()

## Extracting Discrete Representations

Both models can be used to extract discrete representations from audio for tasks beyond compression:

```mermaid
flowchart TD
    subgraph "Discrete Representation Extraction"
        A["Audio Waveform"] --> B["EncodecModel.encode()"]
        B --> C["Discrete Codes"]
        C --> D1["Storage/Transmission"]
        C --> D2["Language Model Processing"]
        C --> D3["Audio Analysis"]
    end
```

### Example Code:

```python
# Encode audio to get discrete codes
encoded_frames = model.encode(wav)
codes = torch.cat([encoded[0] for encoded in encoded_frames], dim=-1)  # [B, n_q, T]
```

For the 48kHz model, the output includes both codes and scales:

```python
# 48kHz model encoding
encoded_frames = model.encode(wav)
# encoded_frames is a list of tuples (codes, scale) for each frame
```

Sources: [README.md:155-188]()

## Language Models

Both the 24kHz and 48kHz models have associated pre-trained language models that can provide additional compression (up to 40%) without quality loss. These language models predict the next tokens in the discrete representation and enable entropy coding.

The language model can be enabled with the `--lm` flag in the command-line interface or programmatically in the API.

Sources: [README.md:10-13]()

## Performance Considerations

- **Memory Usage**: The models process entire audio files or chunks at once, which can lead to high memory usage for long files.
- **Distributed Training**: The models do not use DistributedDataParallel directly; instead, they use specialized routines in `encodec/distrib.py`.

Sources: [README.md:205-215]()

---

# Page: Compression Algorithm

# Compression Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [encodec/__init__.py](encodec/__init__.py)

</details>



This document details the core compression algorithm used in EnCodec, focusing on Residual Vector Quantization (RVQ) and related techniques that enable high-quality audio compression at various bitrates. For information about the overall system architecture, see [System Architecture](#2), and for details on the specific pre-trained models, see [Models](#2.1).

## Residual Vector Quantization (RVQ)

The core of EnCodec's compression capability lies in its Residual Vector Quantization (RVQ) system, which sits between the encoder and decoder networks in the EnCodec architecture.

### RVQ Process

RVQ works by quantizing the encoder's output into a discrete representation through a series of quantization stages. Each stage quantizes the residual error from the previous stage, gradually refining the representation.

```mermaid
graph LR
    A["EncoderOutput"] --> B["VectorQuantize1"]
    B --> C["CodebookVector1"]
    
    A --> D["ComputeResidual"]
    C --> D
    D --> E["Residual1"]
    
    E --> F["VectorQuantize2"]
    F --> G["CodebookVector2"]
    
    E --> H["ComputeResidual"]
    G --> H
    H --> I["Residual2"]
    
    I --> J["..."]
    J --> K["VectorQuantizeN"]
    K --> L["CodebookVectorN"]
    
    C --> M["SumQuantizedVectors"]
    G --> M
    L --> M
    M --> N["QuantizedRepresentation"]
    
    N --> O["DecoderInput"]

    classDef default font-size:12px;
```

**Diagram: EnCodec Residual Vector Quantization Process**

The RVQ process in EnCodec follows these steps:

1. The encoder produces a continuous latent representation
2. The first quantizer maps this representation to the nearest vector in its codebook
3. The quantization error (residual) is calculated by subtracting the quantized vector from the original
4. The next quantizer processes this residual
5. This process repeats for each successive quantizer
6. The final quantized representation is the sum of all codebook vectors

Sources: [README.md:13-21](), [README.md:166-183]()

### Bandwidth and Codebook Configuration

EnCodec supports multiple compression rates by varying the number of codebooks used in the RVQ process. This configuration directly impacts the bitrate and quality of the compressed audio.

```mermaid
graph TD
    A["set_target_bandwidth()"] --> B["Codebook Selection"]
    
    B --> C["1.5kbps"]
    C --> D["2 Codebooks (24kHz model only)"]
    
    B --> E["3kbps"]
    E --> F["4 Codebooks (24kHz model)"]
    E --> G["2 Codebooks (48kHz model)"]
    
    B --> H["6kbps"]
    H --> I["8 Codebooks (24kHz model)"]
    H --> J["4 Codebooks (48kHz model)"]
    
    B --> K["12kbps"]
    K --> L["16 Codebooks (24kHz model)"]
    K --> M["8 Codebooks (48kHz model)"]
    
    B --> N["24kbps"]
    N --> O["32 Codebooks (24kHz model)"]
    N --> P["16 Codebooks (48kHz model)"]
```

**Diagram: Bandwidth to Codebook Mapping in EnCodec**

The relationship between bandwidth and codebook count differs between the 24kHz and 48kHz models:

| Target Bandwidth | 24kHz Model Codebooks | 48kHz Model Codebooks |
|------------------|------------------------|------------------------|
| 1.5 kbps         | 2                      | Not supported          |
| 3 kbps           | 4                      | 2                      |
| 6 kbps           | 8                      | 4                      |
| 12 kbps          | 16                     | 8                      |
| 24 kbps          | 32                     | 16                     |

The 48kHz model uses half as many codebooks for each bandwidth target because its frame rate is twice that of the 24kHz model.

Sources: [README.md:10-13](), [README.md:166-171]()

## Language Model Enhancement

EnCodec provides an optional language model that can further compress the quantized representation by up to 40% without additional quality loss. This is achieved through entropy coding based on the predictions of the language model.

```mermaid
graph LR
    A["RVQ Codes"] --> B["EncodecLanguageModel"]
    B --> C["TokenProbabilityPrediction"]
    C --> D["EntropyCoder"]
    D --> E["CompressedBitstream"]
    
    F["EntropyCoder"] --> G["EncodecLanguageModel"]
    G --> H["CodeReconstruction"]
    H --> I["EncodecDecoder"]
```

**Diagram: Language Model Compression Flow**

The language model predicts the probability distribution of the next token in the quantized representation based on the previous tokens. This statistical model allows for more efficient entropy coding, which is activated using the `--lm` flag in the CLI or appropriate API parameters.

Sources: [README.md:11-13](), [README.md:129-131]()

## Compression and Decompression Flow

The full compression flow in EnCodec involves several stages, from audio input to encoded representation and back.

```mermaid
graph TD
    A["AudioInput"] --> B["convert_audio()"]
    B --> C["EncodecModel.encode()"]
    C --> D["LatentRepresentation"]
    D --> E["RVQ Quantization"]
    
    F["model.set_target_bandwidth()"] --> G["CodebookSelection"]
    G --> E
    
    E --> H["QuantizedCodes"]
    
    H --> I{"--lm flag?"}
    I -->|Yes| J["LanguageModel"]
    I -->|No| K["Store/TransmitCodes"]
    J --> K
    
    K --> L["EncodecModel.decode()"]
    L --> M["AudioOutput"]
```

**Diagram: EnCodec Compression and Decompression Flow**

The compression and decompression process consists of:

1. **Audio Input**: The audio is converted to the appropriate sample rate and channel configuration using `convert_audio()`
2. **Encoding**: The `encode()` method converts the audio into a latent representation
3. **Quantization**: The RVQ process quantizes this representation into discrete codes
4. **Entropy Coding** (optional): If the language model is used (`--lm` flag), entropy coding further compresses the representation
5. **Storage/Transmission**: The compressed representation is stored or transmitted
6. **Decoding**: The `decode()` method reconstructs the audio from the quantized representation

Sources: [README.md:114-131](), [README.md:156-183]()

## Implementation and Usage

The compression algorithm is implemented in the EnCodec model class and exposed through utility functions for ease of use.

### Setting Bandwidth

The target bandwidth determines how many codebooks are used in the RVQ process:

```python
# Example of setting target bandwidth
model = EncodecModel.encodec_model_24khz()  # 24kHz model instance
model.set_target_bandwidth(6.0)  # Uses 8 codebooks for 24kHz model
```

Sources: [README.md:166-171]()

### Extracting Discrete Codes

To extract the discrete codes that represent the compressed audio:

```python
# Load and process audio
wav, sr = torchaudio.load("audio.wav")
wav = convert_audio(wav, sr, model.sample_rate, model.channels)
wav = wav.unsqueeze(0)

# Extract discrete codes
with torch.no_grad():
    encoded_frames = model.encode(wav)
codes = torch.cat([encoded[0] for encoded in encoded_frames], dim=-1)  # [B, n_q, T]
```

For the 48kHz model, which processes audio in 1-second chunks with 1% overlap, the output of `model.encode(wav)` is a list of tuples, each containing codes and a scale value. The scale is needed to properly reconstruct the audio during decoding.

Sources: [README.md:172-183](), [README.md:185-189]()

### Compression and Decompression API

EnCodec provides utility functions for compression and decompression:

```python
from encodec import compress, decompress

# Compress audio file
compressed_file = compress("input.wav", "output.ecdc", bitrate=6.0)

# Decompress back to audio
decompressed_file = decompress("output.ecdc", "restored.wav")
```

These functions provide a simpler interface to the underlying model, handling file I/O and format conversion automatically.

Sources: [encodec/__init__.py:12-13](), [README.md:114-115]()

## Performance Characteristics

The EnCodec compression algorithm offers a trade-off between bitrate and audio quality:

- Lower bitrates (1.5-3 kbps) provide functional audio quality suitable for speech
- Medium bitrates (6 kbps) offer good overall quality for most audio content
- Higher bitrates (12-24 kbps) deliver high-fidelity audio suitable for music

When combined with the language model, these bitrates can be reduced by up to 40% while maintaining the same audio quality.

Sources: [README.md:10-13](), [README.md:11-13]()

## Operational Differences Between Models

A key technical detail to note is the difference in how the 24kHz and 48kHz models handle audio:

1. **24kHz Model**:
   - Processes monophonic audio
   - Handles the entire audio at once

2. **48kHz Model**:
   - Processes stereophonic audio
   - Segments audio into 1-second chunks with 1% overlap
   - Normalizes audio to unit scale during encoding
   - Stores scale information along with codes for proper reconstruction

This difference affects how encoding and decoding are implemented and how the codes are structured and handled.

Sources: [README.md:6-8](), [README.md:185-189]()

---

# Page: Balancer

# Balancer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [encodec/balancer.py](encodec/balancer.py)

</details>



## Introduction and Purpose

The Balancer component in EnCodec is a specialized module designed to stabilize the training process when dealing with multiple loss functions of varying scales. It serves as a critical mechanism for appropriately weighting and combining different losses, preventing gradient issues that can arise during neural audio codec training. This page covers the Balancer's architecture, functionality, and usage within the EnCodec system.

For information about the compression algorithm that works alongside the Balancer, see [Compression Algorithm](#2.2).

Sources: [encodec/balancer.py:31-119]()

## Role in the EnCodec System

The Balancer occupies a strategic position within the EnCodec architecture, serving as an intermediary between multiple loss components and the model's training process. It addresses a common challenge in multi-objective training: how to properly weight and combine loss functions that operate at different scales and may otherwise destabilize the training process.

```mermaid
graph TD
    subgraph "EnCodec Training Pipeline"
        A["Audio Input"] --> B["EnCodec Model"]
        B --> C["Encoder"]
        C --> D["RVQ (Quantization)"]
        D --> E["Decoder"]
        E --> F["Reconstructed Audio"]
        
        F --> G["Loss Computation"]
        A --> G
        
        G -->|"loss_1, loss_2, ..."| H["Balancer"]
        H -->|"Combined Gradient"| B
        
        I["MS-STFT Discriminator"] --> G
        J["Perceptual Losses"] --> G
        K["Reconstruction Losses"] --> G
    end
```

The Balancer is particularly important in EnCodec because the system uses multiple loss terms that may have significantly different magnitudes, including reconstruction losses, adversarial losses from the MS-STFT discriminator, and potentially other perceptual metrics.

Sources: [encodec/balancer.py:31-37](), [CHANGELOG.md:9]()

## Balancer Architecture

The Balancer consists of several key components that work together to normalize and combine losses:

```mermaid
classDiagram
    class Balancer {
        -weights: Dict[str, float]
        -rescale_grads: bool
        -total_norm: float
        -averager: function
        -per_batch_item: bool
        -epsilon: float
        -monitor: bool
        -_metrics: Dict[str, Any]
        +metrics() Dict[str, Any]
        +backward(losses, input) void
    }
    
    class averager {
        <<function>>
        -fix: Dict[str, float]
        -total: Dict[str, float]
        +_update(metrics, weight) Dict[str, float]
    }
    
    Balancer --> averager : uses
```

The Balancer's structure is defined by its configuration parameters and the exponential moving average (EMA) mechanism implemented through the `averager` function.

Sources: [encodec/balancer.py:10-28](), [encodec/balancer.py:31-81]()

## Configuration Parameters

The Balancer can be fine-tuned through the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `weights` | `Dict[str, float]` | Required | Weight coefficient for each loss |
| `rescale_grads` | `bool` | `True` | Whether to rescale gradients |
| `total_norm` | `float` | `1.0` | Reference norm when rescaling gradients |
| `ema_decay` | `float` | `0.999` | EMA decay for averaging the norms |
| `per_batch_item` | `bool` | `True` | Whether to compute averaged norm per batch item |
| `epsilon` | `float` | `1e-12` | Epsilon value for numerical stability |
| `monitor` | `bool` | `False` | Whether to store additional ratio metrics |

These parameters give users fine-grained control over how the Balancer combines and scales different loss components.

Sources: [encodec/balancer.py:54-69]()

## How the Balancer Works

The Balancer's operation can be divided into several steps, all of which occur within the `backward()` method:

```mermaid
flowchart TD
    A["Input: losses dictionary\nand model input tensor"] --> B["Compute individual gradients\nfor each loss"]
    B --> C["Calculate gradient norms"]
    C --> D["Apply EMA to norms via averager"]
    D --> E["Compute scaling factors"]
    
    E -->|"rescale_grads=True"| F["Scale gradients using ratios\nand total_norm"]
    E -->|"rescale_grads=False"| G["Simply weight gradients\nusing weights dictionary"]
    
    F --> H["Combine all gradients"]
    G --> H
    
    H --> I["Perform backward pass\nwith combined gradient"]
```

When the Balancer is initialized with `rescale_grads=True` (the default), it not only applies the specified weights to each loss but also normalizes the gradient contributions based on their historical magnitudes. This helps prevent any single loss from dominating the optimization process due to its scale rather than its importance.

Sources: [encodec/balancer.py:83-118]()

## Gradient Computation and Scaling

The core functionality of the Balancer is in how it handles gradients:

1. **Gradient Computation**: For each loss, the Balancer computes the gradient with respect to the input tensor.
2. **Norm Calculation**: It calculates the norm of each gradient, either per batch item or globally.
3. **Averaging**: It applies an exponential moving average to the norms to smooth out fluctuations.
4. **Scaling**: If `rescale_grads=True`, it scales each gradient so that its contribution to the total is proportional to its weight, regardless of its original magnitude.

This process ensures that losses with larger gradients don't dominate the training process simply because of their scale.

Sources: [encodec/balancer.py:83-118]()

## Exponential Moving Average Mechanism

The Balancer utilizes an exponential moving average (EMA) through the `averager` function to track the historical magnitudes of different loss gradients:

```mermaid
flowchart LR
    A["New gradient norm"] --> B["averager function"]
    C["Historical EMA value"] --> B
    B --> D["Updated EMA value"]
    D -->|"Next iteration"| C
```

This EMA mechanism helps stabilize training by preventing the optimization process from being overly influenced by temporary fluctuations in loss values or gradients.

Sources: [encodec/balancer.py:10-28]()

## Usage Example

The Balancer is typically used during the training phase of the EnCodec model. Here is an example of how it would be integrated into a training loop:

```
weights = {'reconstruction_loss': 1, 'perceptual_loss': 4}
balancer = Balancer(weights, rescale_grads=True)

# During training
losses = {}
losses['reconstruction_loss'] = compute_reconstruction_loss(x, y)
losses['perceptual_loss'] = compute_perceptual_loss(x, y)

if model.training:
    balancer.backward(losses, x)
```

This pattern allows the model to learn from multiple loss signals while maintaining training stability.

Sources: [encodec/balancer.py:40-48]()

## Technical Considerations

### Distributed Training Compatibility

The Balancer documentation notes potential issues when using it with DistributedDataParallel, particularly if some losses are not handled by the Balancer. In such cases, the recommended approach is to use `encodec.distrib.sync_grad(model.parameters())` and `encodec.distrib.sync_buffers(model.buffers())` as safer alternatives.

### Metrics and Monitoring

When initialized with `monitor=True`, the Balancer provides additional metrics that track the ratio of each loss contribution to the total. These metrics can be accessed through the `metrics` property and may be useful for debugging or analyzing the training process.

Sources: [encodec/balancer.py:49-53](), [encodec/balancer.py:102-106]()

## Conclusion

The Balancer is a critical component in the EnCodec system that helps manage the complex interplay of multiple loss functions during training. By appropriately weighting and scaling gradients, it ensures that the model learns effectively from all loss signals, regardless of their inherent scales. This results in more stable training and better overall performance of the neural audio codec.

Sources: [encodec/balancer.py:31-119](), [CHANGELOG.md:9]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [encodec/__init__.py](encodec/__init__.py)
- [encodec/__main__.py](encodec/__main__.py)

</details>



This guide provides an overview of the different ways to use the EnCodec neural audio codec. You'll learn how to compress and decompress audio using the command-line interface, Python API, and Hugging Face Transformers integration. For installation instructions, please see [Installation](#1.1).

## Usage Options Overview

EnCodec provides three primary interfaces for audio compression and decompression:

```mermaid
flowchart TD
    A["EnCodec System"]
    
    A --> B["Command Line Interface<br>(encodec command)"]
    A --> C["Python API<br>(encodec package)"]
    A --> D["Hugging Face Transformers<br>(EncodecModel)"]
    
    B --> B1["Compression<br>Audio → .ecdc"]
    B --> B2["Decompression<br>.ecdc → Audio"]
    B --> B3["One-step Cycle<br>Audio → Audio"]
    
    C --> C1["compress() function"]
    C --> C2["decompress() function"]
    C --> C3["EncodecModel class"]
    
    D --> D1["model.encode()"]
    D --> D2["model.decode()"]
    D --> D3["Discrete code extraction"]
```

Sources: [README.md:100-153](), [encodec/__init__.py:10-13]()

## Command-Line Interface

The command-line interface allows you to compress and decompress audio files directly from your terminal. The `encodec` command can be used in three primary modes:

### Compression
```
encodec [-b BANDWIDTH] [-f] [--hq] [--lm] INPUT_FILE [OUTPUT_FILE]
```

This converts audio files to EnCodec's compressed format (`.ecdc`). If OUTPUT_FILE is omitted, it defaults to INPUT_FILE with the `.ecdc` extension.

### Decompression
```
encodec [-f] [-r] ENCODEC_FILE [OUTPUT_WAV_FILE]
```

This converts compressed `.ecdc` files back to WAV format. If OUTPUT_WAV_FILE is omitted, it defaults to the input file name with `.wav` extension.

### Compression + Decompression
```
encodec [-r] [-b BANDWIDTH] [-f] [--hq] [--lm] INPUT_FILE OUTPUT_WAV_FILE
```

When OUTPUT_WAV_FILE has the `.wav` extension, EnCodec performs both compression and decompression in a single step without storing the intermediate `.ecdc` file.

#### Key Command-Line Options

| Option | Description |
|--------|-------------|
| `-b`, `--bandwidth` | Target bandwidth in kbps (1.5, 3, 6, 12, or 24) |
| `-q`, `--hq` | Use the 48kHz stereophonic model (default is 24kHz monophonic) |
| `-l`, `--lm` | Use language model for further compression |
| `-f`, `--force` | Overwrite output file if it exists |
| `-r`, `--rescale` | Automatically rescale output to avoid clipping |

For more detailed information, see [Command Line Interface](#3.1).

Sources: [README.md:100-153](), [encodec/__main__.py:18-53]()

## Python API

The Python API provides programmatic access to EnCodec's functionality through the following key components:

```mermaid
classDiagram
    class "EncodecModel" {
        +encodec_model_24khz()
        +encodec_model_48khz()
        +encode(wav)
        +decode(codes)
        +set_target_bandwidth(bandwidth)
    }
    
    class "API Functions" {
        +compress(model, wav, use_lm=False)
        +decompress(data)
    }
    
    class "User Code" {
        +load_audio()
        +process_audio()
    }
    
    "User Code" --> "EncodecModel" : instantiates
    "User Code" --> "API Functions" : calls
    "API Functions" --> "EncodecModel" : uses
```

### Basic Compression and Decompression

The simplest way to use EnCodec programmatically is through the `compress` and `decompress` functions:

```python
from encodec import compress, decompress
import torchaudio
from encodec.model import EncodecModel

# Load a model
model = EncodecModel.encodec_model_24khz()
model.set_target_bandwidth(6.0)  # 6kbps target

# Load audio
wav, sr = torchaudio.load("input.wav")
# Convert to the format expected by the model
from encodec.utils import convert_audio
wav = convert_audio(wav, sr, model.sample_rate, model.channels)

# Compress
compressed_data = compress(model, wav)

# Decompress
decoded_audio, sample_rate = decompress(compressed_data)
```

For more detailed information, see [Python API](#3.2).

Sources: [README.md:154-183](), [encodec/__init__.py:10-13]()

## Extracting Discrete Representations

A key feature of EnCodec is the ability to extract discrete codes from audio, which is particularly useful for machine learning tasks:

```python
from encodec import EncodecModel
from encodec.utils import convert_audio
import torchaudio
import torch

# Load model
model = EncodecModel.encodec_model_24khz()
model.set_target_bandwidth(6.0)  # Sets n_q = 8 codebooks for 6kbps

# Load and pre-process audio
wav, sr = torchaudio.load("input.wav")
wav = convert_audio(wav, sr, model.sample_rate, model.channels)
wav = wav.unsqueeze(0)

# Extract discrete codes
with torch.no_grad():
    encoded_frames = model.encode(wav)
codes = torch.cat([encoded[0] for encoded in encoded_frames], dim=-1)  # [B, n_q, T]
```

Note: The 48kHz model processes audio by 1-second chunks with 1% overlap and renormalizes to unit scale. For this model, `model.encode(wav)` returns a list of tuples `(codes, scale)` for each frame.

Sources: [README.md:154-188]()

## Hugging Face Transformers Integration

EnCodec is integrated with the Hugging Face Transformers library, providing access to pretrained models and enabling easy integration with other Hugging Face tools:

```python
from datasets import load_dataset, Audio
from transformers import EncodecModel, AutoProcessor

# Load model and processor
model = EncodecModel.from_pretrained("facebook/encodec_24khz")
processor = AutoProcessor.from_pretrained("facebook/encodec_24khz")

# Load audio data
dataset = load_dataset("your_audio_dataset")
dataset = dataset.cast_column("audio", Audio(sampling_rate=processor.sampling_rate))
audio_sample = dataset[0]["audio"]["array"]

# Pre-process input
inputs = processor(raw_audio=audio_sample, sampling_rate=processor.sampling_rate, return_tensors="pt")

# Encode and decode
encoder_outputs = model.encode(inputs["input_values"], inputs["padding_mask"])
audio_values = model.decode(encoder_outputs.audio_codes, encoder_outputs.audio_scales, inputs["padding_mask"])[0]

# Alternative: use forward pass
audio_values = model(inputs["input_values"], inputs["padding_mask"]).audio_values

# Extract discrete codebook representation for language modeling tasks
audio_codes = model(inputs["input_values"], inputs["padding_mask"]).audio_codes
```

For more detailed information, see [Hugging Face Integration](#3.3).

Sources: [README.md:36-81]()

## Model Capabilities and Limitations

```mermaid
graph TD
    subgraph "24kHz Causal Model"
        A1["mono audio"]
        B1["Bandwidths: 1.5, 3, 6, 12, 24 kbps"]
        C1["Codebooks: 2, 4, 8, 16, 32"]
    end
    
    subgraph "48kHz Non-causal Model"
        A2["stereo audio"]
        B2["Bandwidths: 3, 6, 12, 24 kbps"]
        C2["Codebooks: 2, 4, 8, 16"]
        D2["1s chunks with 1% overlap"]
    end
    
    E["Language Model Integration"]
    E --> F["Additional 40% compression"]
    E --> G["Same audio quality"]
    E --> H["Slower processing"]
```

### Bandwidth Selection

EnCodec provides multiple bandwidth options that trade off between compression ratio and audio quality:

| Model | Bandwidth Options | Codebooks Used |
|-------|-------------------|----------------|
| 24 kHz (mono) | 1.5, 3, 6, 12, 24 kbps | 2, 4, 8, 16, 32 |
| 48 kHz (stereo) | 3, 6, 12, 24 kbps | 2, 4, 8, 16 |

The number of codebooks (n_q) used is determined by the selected bandwidth. Higher bandwidth uses more codebooks and provides better audio quality.

### Memory Usage Considerations

When processing long audio files, be aware that EnCodec processes the entire file at once, which can lead to high memory usage. The implementation does not currently support streaming or chunking of long files (except for the 48kHz model which processes in 1-second chunks).

Sources: [README.md:5-15](), [README.md:204-211]()

## Technical Implementation Details

The EnCodec system is implemented across several key files:

- `encodec/__init__.py`: Exposes the main API (`EncodecModel`, `compress`, `decompress`)
- `encodec/__main__.py`: Implements the command-line interface
- `encodec/model.py`: Contains the `EncodecModel` class definition
- `encodec/compress.py`: Contains the compression and decompression algorithms

The primary workflow involves:
1. Loading or converting audio to the format expected by the model
2. Encoding the audio through the neural codec
3. Optional: applying language model for further compression
4. Decoding the compressed representation back to audio

Sources: [encodec/__init__.py:10-13](), [encodec/__main__.py:1-123]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [encodec/__main__.py](encodec/__main__.py)

</details>



This page details the command-line interface (CLI) provided by EnCodec for audio compression and decompression tasks. The CLI offers a simple way to interact with EnCodec's neural audio codec capabilities without writing Python code. For programmatic usage, see the [Python API](#3.2).

## Overview

EnCodec provides a CLI that allows users to:
1. Compress audio files to the `.ecdc` format using neural audio compression
2. Decompress `.ecdc` files back to WAV format
3. Perform compression followed by immediate decompression for quality testing

The CLI automatically handles necessary audio conversions, including resampling and channel adjustment based on the selected model.

```mermaid
flowchart TD
    A["User Command"] --> B["Command Parser"]
    B --> C{"Operation Type?"}
    C -->|"Input = .ecdc"| D["Decompression"]
    C -->|"Input = audio\nOutput = .ecdc"| E["Compression"]
    C -->|"Input = audio\nOutput = .wav"| F["Compress + Decompress"]
    
    D --> G["Write WAV File"]
    E --> H["Write .ecdc File"]
    F --> G
```

Sources: [encodec/__main__.py:80-123](), [README.md:100-152]()

## Installation and Invocation

The EnCodec CLI can be invoked in two ways:

```
python -m encodec [options] [arguments]
```

Or, after installation:

```
encodec [options] [arguments]
```

Sources: [README.md:100-107]()

## Command Syntax and Operations

The basic command structure is:

```
encodec [options] input_file [output_file]
```

EnCodec automatically determines the operation type based on file extensions:

```mermaid
flowchart LR
    A["Command Input"] --> B{"Input file type?"}
    B -->|".ecdc file"| C["Decompress"]
    B -->|"Audio file"| D{"Output file type?"}
    D -->|".ecdc"| E["Compress"]
    D -->|".wav"| F["Compress + Decompress"]
    D -->|"Not specified"| G["Default to .ecdc"]
```

Sources: [encodec/__main__.py:80-123](), [README.md:100-152]()

### Compression

To compress an audio file:

```
encodec [-b BANDWIDTH] [-f] [--hq] [--lm] INPUT_FILE [OUTPUT_FILE]
```

If `OUTPUT_FILE` is not specified, it defaults to the input filename with the `.ecdc` extension.

The compression process:

```mermaid
flowchart TD
    A["Input Audio"] --> B["Load with torchaudio"]
    B --> C["Convert to model format"]
    C --> D["Compress with model"]
    D --> E["Write .ecdc file"]
    
    F["Command Line Arguments"] -->|"selects"| G["Model Type"]
    G -->|"feeds into"| C
    F -->|"sets"| H["Target Bandwidth"]
    H -->|"configures"| D
    F -->|"enables/disables"| I["Language Model"]
    I -->|"optionally enhances"| D
```

Sources: [encodec/__main__.py:102-113](), [README.md:121-134]()

### Decompression

To decompress an `.ecdc` file:

```
encodec [-f] [-r] ENCODEC_FILE [OUTPUT_WAV_FILE]
```

If `OUTPUT_WAV_FILE` is not specified, it defaults to the input filename with the `.wav` extension and a `_decompressed` suffix.

The decompression process:

```mermaid
flowchart TD
    A["Input .ecdc file"] --> B["Read bytes"]
    B --> C["decompress() function"]
    C --> D["Check for clipping"]
    D --> E["Save audio to WAV"]
    
    F["--rescale option"] -->|"influences"| D
    D -->|"if rescale=True"| G["Automatically adjust volume"]
    D -->|"if rescale=False"| H["Preserve original volume"]
```

Sources: [encodec/__main__.py:92-94](), [README.md:136-144]()

### Compression + Decompression

For testing quality or evaluating different settings:

```
encodec [-r] [-b BANDWIDTH] [-f] [--hq] [--lm] INPUT_FILE OUTPUT_WAV_FILE
```

This performs compression followed by immediate decompression without saving the intermediate `.ecdc` file.

Sources: [encodec/__main__.py:114-119](), [README.md:146-152]()

## Command-Line Options

The EnCodec CLI provides several options to control the compression and decompression processes:

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--bandwidth` | `-b` | Target bandwidth in kbps (1.5, 3, 6, 12, or 24) | 6.0 |
| `--hq` | `-q` | Use high-quality 48kHz stereo model | False |
| `--lm` | `-l` | Use language model for better compression (slower) | False |
| `--force` | `-f` | Overwrite output file if it exists | False |
| `--decompress_suffix` | `-s` | Suffix for decompressed output file | "_decompressed" |
| `--rescale` | `-r` | Automatically rescale to avoid clipping | False |

Sources: [encodec/__main__.py:22-53]()

### Bandwidth Selection

The bandwidth option `-b` controls the quality and size of the compressed audio:

| Bandwidth | 24kHz Model Codebooks | 48kHz Model Codebooks | Approx. Compression Ratio |
|-----------|------------------------|------------------------|---------------------------|
| 1.5 kbps  | 2 | Not supported | ~96:1 |
| 3 kbps    | 4 | 2 | ~48:1 |
| 6 kbps    | 8 | 4 | ~24:1 |
| 12 kbps   | 16 | 8 | ~12:1 |
| 24 kbps   | 32 | 16 | ~6:1 |

Sources: [README.md:10-13](), [README.md:166-172]()

### Model Selection with --hq

EnCodec provides two models:
- Default: 24 kHz monophonic model (general audio)
- HQ (`--hq`): 48 kHz stereophonic model (optimized for music)

```mermaid
flowchart LR
    A["User Command"] --> B{"--hq flag?"}
    B -->|"Yes"| C["48kHz Stereo Model\n(encodec_48khz)"]
    B -->|"No"| D["24kHz Mono Model\n(encodec_24khz)"]
    
    C --> E["Supports 3, 6, 12, 24 kbps"]
    D --> F["Supports 1.5, 3, 6, 12, 24 kbps"]
    
    C -->|"processes"| G["Audio in 1s chunks\nwith 1% overlap"]
    D -->|"processes"| H["Full audio at once"]
```

Sources: [encodec/__main__.py:103-106](), [README.md:6-13]()

## Implementation Details

The CLI is implemented in the `__main__.py` module and leverages several key functions:

1. `get_parser()`: Defines and configures the command-line argument parser
2. `main()`: Entry point that processes arguments and calls appropriate functions
3. `compress()`: Performs compression using the selected model
4. `decompress()`: Extracts audio from compressed data
5. `check_output_exists()`: Validates output path
6. `check_clipping()`: Warns about potential audio clipping

Sources: [encodec/__main__.py:22-53](), [encodec/__main__.py:80-123]()

### Audio Processing Flow

The underlying processing flow for audio compression:

```mermaid
flowchart TD
    A["Audio Input"] --> B["torchaudio.load()"]
    B --> C["convert_audio()"]
    C --> D["Model Selection"]
    D -->|"24kHz"| E["Mono Model"]
    D -->|"48kHz"| F["Stereo Model"]
    
    E --> G["Set Target Bandwidth"]
    F --> G
    G --> H["compress()"]
    
    I["Language Model"] -.->|"Optional"| H
    
    H --> J["Write output"]
    J -->|".ecdc"| K["Compressed File"]
    J -->|".wav"| L["decompress()"]
    L --> M["save_audio()"]
```

Sources: [encodec/__main__.py:108-119]()

## Example Commands

### Basic Compression
```
encodec input.wav
```
Compresses `input.wav` to `input.ecdc` at the default 6 kbps.

### Compression with Custom Bandwidth
```
encodec -b 12 input.wav output.ecdc
```
Compresses `input.wav` to `output.ecdc` at 12 kbps.

### High-Quality Stereo Compression
```
encodec --hq input.wav
```
Uses the 48 kHz stereophonic model for higher quality music compression.

### Enhanced Compression with Language Model
```
encodec --lm input.wav
```
Uses the language model for further compression (slower processing).

### Decompression
```
encodec input.ecdc output.wav
```
Decompresses `input.ecdc` to `output.wav`.

### Compression and Immediate Decompression
```
encodec input.wav output.wav
```
Performs a compression/decompression cycle without saving the intermediate file.

Sources: [README.md:121-152]()

## Troubleshooting

### Clipping
If audio output is clipping, use the `-r` option to automatically rescale:
```
encodec -r input.ecdc output.wav
```

### File Already Exists
If the output file already exists, use `-f` to force overwrite:
```
encodec -f input.wav output.ecdc
```

### Memory Issues with Long Files
The EnCodec CLI processes files in their entirety. For very long audio files, this may lead to out-of-memory errors. Consider processing shorter segments separately.

Sources: [encodec/__main__.py:68-77](), [README.md:206-211]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [encodec/__init__.py](encodec/__init__.py)

</details>



This page documents the EnCodec Python API for programmatic audio compression and decompression. The API provides both high-level and low-level functions to integrate EnCodec's neural audio codec capabilities into your Python applications. For command-line usage, see [Command Line Interface](#3.1).

## API Overview

The EnCodec Python API consists of two main interfaces:

1. **High-level API**: Simple functions for compressing and decompressing audio files
2. **Low-level API**: Direct access to the EnCodec models for fine-grained control and advanced features

```mermaid
graph TD
    A["EnCodec Python API"] --> B["High-Level API"]
    A --> C["Low-Level API"]
    
    B --> D["compress()"]
    B --> E["decompress()"]
    
    C --> F["EncodecModel"]
    F --> G["encode()"]
    F --> H["decode()"]
    F --> I["set_target_bandwidth()"]
    F --> J["encodec_model_24khz()"]
    F --> K["encodec_model_48khz()"]
    
    L["Utilities"] --> M["convert_audio()"]
```

Sources: [encodec/__init__.py:10-13](), [README.md:109-111](), [README.md:158-183]()

## Installation

The EnCodec Python API is available as part of the EnCodec package. You can install it via pip:

```
pip install -U encodec  # stable release
pip install -U git+https://git@github.com/facebookresearch/encodec#egg=encodec  # bleeding edge
```

After installation, you can import the necessary functions and classes from the `encodec` package:

```python
from encodec import EncodecModel, compress, decompress
```

Sources: [README.md:89-96](), [encodec/__init__.py:10-13]()

## High-Level API

The high-level API provides simple functions for compressing and decompressing audio without needing to understand the underlying model details.

### Compression and Decompression

```mermaid
flowchart LR
    A["Audio File"] --> B["compress()"]
    B --> C[".ecdc File"]
    C --> D["decompress()"]
    D --> E["Reconstructed Audio"]
    
    F["Parameters"] --> B
    F --> D
    
    subgraph "Parameters"
        G["target_bandwidth"]
        H["model (24kHz/48kHz)"]
        I["use_lm (language model)"]
    end
```

Sources: [README.md:109-111](), [encodec/__init__.py:12-13]()

#### Compression Function

The `compress()` function takes an audio file and compresses it using the specified parameters:

```python
from encodec import compress

# Compress an audio file to 6 kbps
compress("input_audio.wav", "output_file.ecdc", target_bandwidth=6.0)

# Compress using the high-quality 48kHz model
compress("input_audio.wav", "output_file.ecdc", target_bandwidth=6.0, use_hq=True)

# Compress with the language model for better compression
compress("input_audio.wav", "output_file.ecdc", target_bandwidth=6.0, use_lm=True)
```

The `compress()` function supports the following parameters:

- `audio_path`: Path to the input audio file
- `output_path`: Path to save the compressed file (with `.ecdc` extension)
- `target_bandwidth`: Target bitrate in kbps (1.5, 3, 6, 12, or 24)
- `use_hq`: Whether to use the high-quality 48kHz model (default: False)
- `use_lm`: Whether to use the language model for entropy coding (default: False)

Sources: [README.md:121-134]()

#### Decompression Function

The `decompress()` function takes a compressed `.ecdc` file and reconstructs the audio:

```python
from encodec import decompress

# Decompress a file
decompress("compressed_file.ecdc", "output_audio.wav")

# Decompress with rescaling to avoid clipping
decompress("compressed_file.ecdc", "output_audio.wav", rescale=True)
```

The `decompress()` function supports the following parameters:

- `encoded_path`: Path to the compressed `.ecdc` file
- `output_path`: Path to save the reconstructed audio (usually `.wav`)
- `rescale`: Whether to rescale the output to avoid clipping (default: False)

Sources: [README.md:136-144]()

## Low-Level API

The low-level API provides direct access to the EnCodec models, allowing for fine-grained control and integration with other systems.

### Working with EncodecModel

```mermaid
graph TD
    A["EncodecModel"] --> B["Model Selection"]
    B --> C["encodec_model_24khz()"]
    B --> D["encodec_model_48khz()"]
    
    A --> E["Configuration"]
    E --> F["set_target_bandwidth()"]
    
    A --> G["Operations"]
    G --> H["encode()"]
    G --> I["decode()"]
    
    J["Audio Input"] --> H
    H --> K["Codes (Discrete Representation)"]
    K --> I
    I --> L["Reconstructed Audio"]
    
    M["48kHz Model"] --> N["Audio Scales"]
    N --> I
```

Sources: [README.md:158-183]()

#### Loading Models

EnCodec provides two pre-trained models:

1. A 24kHz monophonic model
2. A 48kHz stereophonic model (high-quality)

```python
from encodec import EncodecModel

# Load the 24kHz model
model = EncodecModel.encodec_model_24khz()

# Load the 48kHz high-quality model
model_hq = EncodecModel.encodec_model_48khz()
```

Sources: [README.md:158-170]()

#### Setting Bandwidth

Before encoding, you need to set the target bandwidth, which determines the number of codebooks used:

```python
# Set the target bandwidth to 6 kbps
model.set_target_bandwidth(6.0)
```

The supported bandwidths and corresponding number of codebooks are:

| Bandwidth | 24kHz Model Codebooks | 48kHz Model Codebooks |
|-----------|------------------------|------------------------|
| 1.5 kbps  | 2                      | Not supported         |
| 3 kbps    | 4                      | 2                     |
| 6 kbps    | 8                      | 4                     |
| 12 kbps   | 16                     | 8                     |
| 24 kbps   | 32                     | 16                    |

Sources: [README.md:166-172]()

#### Encoding and Decoding Audio

To encode audio with EnCodec:

```python
import torch
import torchaudio
from encodec import EncodecModel
from encodec.utils import convert_audio

# Load the model
model = EncodecModel.encodec_model_24khz()
model.set_target_bandwidth(6.0)

# Load and preprocess audio
wav, sr = torchaudio.load("input_audio.wav")
wav = convert_audio(wav, sr, model.sample_rate, model.channels)
wav = wav.unsqueeze(0)  # Add batch dimension

# Encode
with torch.no_grad():
    encoded_frames = model.encode(wav)
    
# Decode
decoded_audio = model.decode(encoded_frames)
```

For the 48kHz model, the encoding process is slightly different as it processes audio in 1-second chunks with a 1% overlap, and includes audio scales:

```python
# Using the 48kHz model
model_hq = EncodecModel.encodec_model_48khz()
model_hq.set_target_bandwidth(6.0)

# Encode (returns a list of (codes, scale) tuples)
with torch.no_grad():
    encoded_frames = model_hq.encode(wav)
    
# Extract codes and scales
codes = [encoded[0] for encoded in encoded_frames]
scales = [encoded[1] for encoded in encoded_frames]

# Decode
decoded_audio = model_hq.decode(codes, scales)
```

Sources: [README.md:172-188]()

## Extracting Discrete Representations

EnCodec can be used to extract discrete token-based representations from audio, which is useful for training language models or other discrete sequence models on audio data.

```mermaid
flowchart LR
    A["Audio Waveform"] --> B["EncodecModel.encode()"]
    B --> C["Encoded Frames"]
    C --> D["Extract Codes"]
    D --> E["Discrete Tokens"]
    E --> F["Language Models / Other Downstream Tasks"]
```

To extract the discrete codes:

```python
import torch
from encodec import EncodecModel
from encodec.utils import convert_audio
import torchaudio

# Load model
model = EncodecModel.encodec_model_24khz()
model.set_target_bandwidth(6.0)

# Load audio
wav, sr = torchaudio.load("input_audio.wav")
wav = convert_audio(wav, sr, model.sample_rate, model.channels)
wav = wav.unsqueeze(0)

# Extract discrete codes
with torch.no_grad():
    encoded_frames = model.encode(wav)
codes = torch.cat([encoded[0] for encoded in encoded_frames], dim=-1)  # [B, n_q, T]
```

The resulting `codes` tensor has shape `[B, n_q, T]`, where:
- `B`: Batch size
- `n_q`: Number of codebooks (depends on the target bandwidth)
- `T`: Sequence length

Sources: [README.md:156-183]()

## Audio Processing Utilities

EnCodec provides utilities for preprocessing audio to match the model's requirements.

### Converting Audio

The `convert_audio()` function in `encodec.utils` helps preprocess audio to match the model's sample rate and channel count:

```python
from encodec.utils import convert_audio
import torchaudio

# Load audio
wav, sr = torchaudio.load("input_audio.wav")

# Convert to match model requirements (e.g., 24kHz mono)
processed_wav = convert_audio(wav, sr, 
                             target_sr=24000,  # model.sample_rate
                             target_channels=1)  # model.channels
```

Sources: [README.md:175-176]()

## Example: Complete Workflow

Here's a complete example demonstrating how to use EnCodec for compressing and decompressing audio programmatically:

```python
import torch
import torchaudio
from encodec import EncodecModel, compress, decompress
from encodec.utils import convert_audio

# High-level API example
compress("input.wav", "compressed.ecdc", target_bandwidth=6.0)
decompress("compressed.ecdc", "reconstructed.wav")

# Low-level API example
model = EncodecModel.encodec_model_24khz()
model.set_target_bandwidth(6.0)

# Load and preprocess audio
wav, sr = torchaudio.load("input.wav")
wav = convert_audio(wav, sr, model.sample_rate, model.channels)
wav = wav.unsqueeze(0)  # Add batch dimension

# Encode and decode
with torch.no_grad():
    encoded_frames = model.encode(wav)
    decoded_audio = model.decode(encoded_frames)

# Save reconstructed audio
torchaudio.save("reconstructed_manual.wav", decoded_audio.squeeze(0), model.sample_rate)

# Extract discrete tokens for other tasks
codes = torch.cat([encoded[0] for encoded in encoded_frames], dim=-1)
print(f"Discrete representation shape: {codes.shape}")
```

Sources: [README.md:109-111](), [README.md:158-183]()

## Integration with Hugging Face Transformers

For integration with the Hugging Face Transformers library, please refer to [Hugging Face Integration](#3.3).

Sources: [README.md:36-81]()

---

# Page: Hugging Face Integration

# Hugging Face Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [encodec/__init__.py](encodec/__init__.py)

</details>



## Overview

This document explains how to use EnCodec with the Hugging Face Transformers library. The integration enables using EnCodec's neural audio codec capabilities within the Hugging Face ecosystem, providing a standardized interface for loading pre-trained models, processing audio, and extracting discrete representations. For information about using EnCodec directly through its Python API, see [Python API](#3.2).

## Integration Basics

EnCodec has been integrated into the Hugging Face Transformers library, making both the 24kHz and 48kHz models available on the Hugging Face Hub. This integration allows users to leverage EnCodec's audio compression capabilities alongside other models in the Transformers ecosystem.

```mermaid
graph TD
    A["User Application"] --> B["🤗 Transformers Library"]
    B --> C["EncodecModel"]
    B --> D["AutoProcessor"]
    
    C --> E["facebook/encodec_24khz"]
    C --> F["facebook/encodec_48khz"]
    
    E --> G["Audio Encoding"]
    F --> G
    G --> H["Audio Decoding"]
    G --> I["Discrete Representation"]
    
    subgraph "EnCodec Core Functionality"
        G
        H
        I
    end
```

Sources: [README.md:36-43](). The EnCodec models are available via Hugging Face's model hub as shown in lines 39-40, with ability to use the models for encoding/decoding audio.

## Installation

To use EnCodec with Hugging Face Transformers, you need to install the required dependencies:

```bash
pip install -U datasets
pip install git+https://github.com/huggingface/transformers.git@main
```

Note that you don't need to install the EnCodec package separately if you're using the Transformers integration, as the necessary functionality is included in the Transformers library.

Sources: [README.md:46-49]()

## Loading Models

EnCodec models can be loaded using the standard Hugging Face model loading pattern. Two pre-trained models are available:

| Model | Hub ID | Sample Rate | Channels | Supported Bandwidths |
|-------|--------|-------------|----------|----------------------|
| 24kHz Model | facebook/encodec_24khz | 24kHz | Mono | 1.5, 3, 6, 12, 24 kbps |
| 48kHz Model | facebook/encodec_48khz | 48kHz | Stereo | 3, 6, 12, 24 kbps |

```python
from transformers import EncodecModel, AutoProcessor

# Load the 24kHz model and its processor
model = EncodecModel.from_pretrained("facebook/encodec_24khz")
processor = AutoProcessor.from_pretrained("facebook/encodec_24khz")

# Alternatively, load the 48kHz model
# model = EncodecModel.from_pretrained("facebook/encodec_48khz")
# processor = AutoProcessor.from_pretrained("facebook/encodec_48khz")
```

Sources: [README.md:59-61]()

## Audio Processing Workflow

The following diagram illustrates the typical workflow when using EnCodec with Hugging Face Transformers:

```mermaid
sequenceDiagram
    participant User
    participant Dataset as "Hugging Face Dataset"
    participant Processor as "AutoProcessor"
    participant Model as "EncodecModel"
    
    User->>Dataset: load_dataset()
    User->>Dataset: cast_column("audio", proper_sampling_rate)
    User->>Dataset: Extract audio sample
    User->>Processor: Process audio (raw_audio, sampling_rate)
    Processor->>User: Return processed inputs
    User->>Model: encode(input_values, padding_mask)
    Model->>User: Return encoder_outputs
    User->>Model: decode(audio_codes, audio_scales, padding_mask)
    Model->>User: Return decoded audio_values
    
    alt Direct Forward Pass
        User->>Model: model(input_values, padding_mask)
        Model->>User: Return output with audio_values
    end
    
    alt Extract Discrete Codes
        User->>Model: model(input_values, padding_mask)
        Model->>User: Return output with audio_codes
    end
```

Sources: [README.md:52-81]()

## Processing Audio Data

Before passing audio to the model, it needs to be preprocessed using the appropriate processor:

```python
from datasets import load_dataset, Audio

# Load an audio dataset
dataset = load_dataset("your_dataset_name", split="train")

# Cast the audio data to the correct sampling rate for the model
dataset = dataset.cast_column("audio", Audio(sampling_rate=processor.sampling_rate))

# Get an audio sample
audio_sample = dataset[0]["audio"]["array"]

# Pre-process the inputs
inputs = processor(
    raw_audio=audio_sample, 
    sampling_rate=processor.sampling_rate, 
    return_tensors="pt"
)
```

The processor handles:
1. Resampling to the required sample rate (24kHz or 48kHz)
2. Converting to the appropriate number of channels (mono or stereo)
3. Creating input tensors and padding masks

Sources: [README.md:52-58, 64-68]()

## Encoding and Decoding

EnCodec's primary functionality is encoding audio into a compressed representation and decoding it back to waveform. With the Hugging Face integration, you can perform these operations in two ways:

### Explicit Encode/Decode

```python
# Explicitly encode the audio
encoder_outputs = model.encode(inputs["input_values"], inputs["padding_mask"])

# Decode the encoded representation
audio_values = model.decode(
    encoder_outputs.audio_codes, 
    encoder_outputs.audio_scales, 
    inputs["padding_mask"]
)[0]
```

### Single Forward Pass

```python
# Combined encode-decode in a single forward pass
audio_values = model(inputs["input_values"], inputs["padding_mask"]).audio_values
```

Sources: [README.md:70-75]()

## Component Architecture

The following diagram shows the relationship between the EnCodec components in the Hugging Face integration:

```mermaid
graph TD
    A["EncodecModel"] --> B["Model Components"]
    A --> C["Forward Method"]
    A --> D["Encode Method"]
    A --> E["Decode Method"]
    
    B --> F["Encoder Network"]
    B --> G["RVQ (Residual Vector Quantization)"]
    B --> H["Decoder Network"]
    
    C --> D
    C --> E
    
    D --> F
    D --> G
    D --> I["EncoderOutput"]
    
    E --> G
    E --> H
    
    I --> J["audio_codes"]
    I --> K["audio_scales"]
    
    L["AutoProcessor"] --> M["Preprocessing Functions"]
    M --> N["Resampling"]
    M --> O["Channel Conversion"]
    M --> P["Padding"]
```

Sources: [README.md:52-81]()

## Extracting Discrete Representations

One of the key features of EnCodec is the ability to extract discrete codebook representations from audio, which can be useful for language modeling tasks or other discrete representation processing:

```python
# Extract discrete codes
output = model(inputs["input_values"], inputs["padding_mask"])
audio_codes = output.audio_codes
```

The `audio_codes` tensor contains the quantized representations from all codebooks. The shape of this tensor depends on:
1. The model used (24kHz or 48kHz)
2. The number of codebooks used (determined by the target bandwidth)

Sources: [README.md:77-80]()

## Bandwidth Control

The number of codebooks used (and thus the compression level) is determined by the target bandwidth. For the Hugging Face models, this is pre-configured, but you can observe which codebooks are active in the model output.

| Model | Bandwidth | Codebooks Used |
|-------|-----------|----------------|
| 24kHz | 1.5 kbps  | 2              |
| 24kHz | 3 kbps    | 4              |
| 24kHz | 6 kbps    | 8              |
| 24kHz | 12 kbps   | 16             |
| 24kHz | 24 kbps   | 32             |
| 48kHz | 3 kbps    | 2              |
| 48kHz | 6 kbps    | 4              |
| 48kHz | 12 kbps   | 8              |
| 48kHz | 24 kbps   | 16             |

Note that the 48kHz model uses half the number of codebooks compared to the 24kHz model for the same bandwidth because it has twice the frame rate.

Sources: [README.md:158-172]()

## Differences Between Models

It's important to note that the 24kHz and 48kHz models have different characteristics:

```mermaid
graph LR
    A["EnCodec Models"] --> B["24kHz Model"]
    A --> C["48kHz Model"]
    
    B --> D["Monophonic Audio"]
    B --> E["24kHz Sample Rate"]
    B --> F["Processes Entire Audio at Once"]
    B --> G["Supports 1.5-24 kbps"]
    
    C --> H["Stereophonic Audio"]
    C --> I["48kHz Sample Rate"]
    C --> J["Processes in 1s Chunks<br>with 1% Overlap"]
    C --> K["Supports 3-24 kbps"]
    C --> L["Includes Audio Scales"]
```

The 48kHz model processes audio in 1-second chunks with a small overlap and normalizes the audio to have unit scale. When using the `encode` method with this model, it returns not just codes but also scale information that must be passed to the decoder.

Sources: [README.md:185-188]()

## Complete Usage Example

Here's a complete example showing how to use EnCodec with Hugging Face Transformers to process audio:

```python
from datasets import load_dataset, Audio
from transformers import EncodecModel, AutoProcessor
import torch

# Load the model and processor
model = EncodecModel.from_pretrained("facebook/encodec_24khz")
processor = AutoProcessor.from_pretrained("facebook/encodec_24khz")

# Load an audio dataset
dataset = load_dataset("hf-internal-testing/librispeech_asr_dummy", "clean", split="validation")
dataset = dataset.cast_column("audio", Audio(sampling_rate=processor.sampling_rate))
audio_sample = dataset[0]["audio"]["array"]

# Pre-process the audio
inputs = processor(raw_audio=audio_sample, sampling_rate=processor.sampling_rate, return_tensors="pt")

# Method 1: Explicit encode-decode
encoder_outputs = model.encode(inputs["input_values"], inputs["padding_mask"])
reconstructed_audio = model.decode(
    encoder_outputs.audio_codes, 
    encoder_outputs.audio_scales,
    inputs["padding_mask"]
)[0]

# Method 2: Single forward pass
output = model(inputs["input_values"], inputs["padding_mask"])
reconstructed_audio = output.audio_values

# Extract discrete codes for other tasks
audio_codes = output.audio_codes
```

Sources: [README.md:52-81]()

## Comparison with Direct EnCodec API

While the Hugging Face integration provides a standardized interface that integrates with the broader Transformers ecosystem, the direct EnCodec API might be preferred in some scenarios. Here's a comparison:

| Feature | Hugging Face Integration | Direct EnCodec API |
|---------|--------------------------|-------------------|
| Model Loading | `EncodecModel.from_pretrained("facebook/encodec_24khz")` | `EncodecModel.encodec_model_24khz()` |
| Audio Processing | Uses AutoProcessor | Manual conversion with `convert_audio()` |
| Bandwidth Control | Pre-configured | Explicit via `model.set_target_bandwidth()` |
| Ecosystem Integration | Works with Datasets, other Transformers | Standalone usage |
| Installation | Requires transformers package | Requires encodec package |

Sources: [README.md:36-43, 52-81, 158-172]()

---

# Page: Technical Details

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [encodec/__init__.py](encodec/__init__.py)
- [setup.py](setup.py)

</details>



This document provides in-depth technical information about the EnCodec implementation. It covers the internal structure, code organization, and key technical components of the neural audio codec. For usage information, see [Usage Guide](#3), and for high-level system architecture, see [System Architecture](#2).

## 1. Implementation Overview

EnCodec is implemented as a PyTorch-based neural audio codec with a focus on high-fidelity compression. The codebase is organized around several key components that work together to achieve efficient audio compression while maintaining audio quality.

```mermaid
flowchart TB
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        PyAPI["Python API"]
        HF["Hugging Face Integration"]
    end

    subgraph "Core Components"
        EncodecModel["EncodecModel Class"]
        compress["compress() function"]
        decompress["decompress() function"]
        
        EncodecModel -->|uses| SEANetEncoder["SEANet Encoder"]
        EncodecModel -->|uses| RVQ["Residual Vector Quantization"]
        EncodecModel -->|uses| SEANetDecoder["SEANet Decoder"]
        
        compress -->|calls| EncodecModel
        decompress -->|calls| EncodecModel
    end
    
    subgraph "Supporting Components"
        MSSTFTD["MS-STFT Discriminator"]
        Balancer["Balancer"]
        AudioUtils["Audio Processing Utilities"]
        DistribUtils["Distributed Training Utilities"]
    end
    
    CLI -->|calls| compress
    CLI -->|calls| decompress
    PyAPI -->|calls| EncodecModel
    PyAPI -->|calls| compress
    PyAPI -->|calls| decompress
    HF -->|wraps| EncodecModel
    
    EncodecModel -->|trained with| MSSTFTD
    EncodecModel -->|trained with| Balancer
    EncodecModel -->|uses| AudioUtils
    EncodecModel -->|can use| DistribUtils
```

Sources: [encodec/__init__.py:10-13](), [encodec/model.py](), [README.md:1-27]()

## 2. Package Structure

EnCodec is organized into a modular package structure with clear separation of concerns:

```mermaid
graph TD
    subgraph "encodec Package"
        init["__init__.py"]
        model["model.py"]
        compress["compress.py"]
        main["__main__.py"]
        
        subgraph "modules"
            seanet["seanet.py"]
            lstm["lstm.py"]
            conv["conv.py"]
        end
        
        subgraph "quantization"
            core["core.py"]
            rvq["rvq.py"]
            ac["ac.py"]
        end
        
        msstftd["msstftd.py"]
        balancer["balancer.py"]
        utils["utils.py"]
        distrib["distrib.py"]
    end
    
    init -->|imports| model
    init -->|imports| compress
    main -->|imports| compress
    
    model -->|uses| modules
    model -->|uses| quantization
    model -->|uses| msstftd
    model -->|uses| balancer
    
    compress -->|uses| model
    compress -->|uses| utils
    
    quantization -->|uses| distrib
```

Sources: [setup.py:46-50](), [encodec/__init__.py:10-13]()

## 3. Core Components

### 3.1. EncodecModel Class

The `EncodecModel` class is the central component that ties everything together, implementing both 24kHz and 48kHz models.

```mermaid
classDiagram
    class EncodecModel {
        +encoder: SEANetEncoder
        +decoder: SEANetDecoder
        +quantizer: ResidualVectorQuantizer
        +sample_rate: int
        +channels: int
        +frame_rate: int
        +set_target_bandwidth(bandwidth)
        +encode(x)
        +decode(codes, scale)
        +forward(x)
        +encodec_model_24khz()
        +encodec_model_48khz()
    }
    
    EncodecModel --> SEANetEncoder
    EncodecModel --> SEANetDecoder
    EncodecModel --> ResidualVectorQuantizer
    EncodecModel --> MSSFTFTDiscriminator
    EncodecModel --> Balancer
```

Key characteristics:
- Models are instantiated through factory methods `encodec_model_24khz()` and `encodec_model_48khz()`
- Target bandwidth is configurable through `set_target_bandwidth()`
- The 24kHz model processes monophonic audio at various bandwidths (1.5, 3, 6, 12, 24 kbps)
- The 48kHz model processes stereophonic audio in 1-second chunks with 1% overlap at bandwidths of 3, 6, 12, and 24 kbps

Sources: [README.md:159-169](), [encodec/__init__.py:12]()

### 3.2. Audio Processing Pipeline

The audio processing pipeline involves several stages from input to compressed representation and back:

```mermaid
flowchart LR
    audio["Raw Audio"] -->|"convert_audio()"| preprocessed["Preprocessed Audio"]
    preprocessed -->|"model.encode()"| codes["Quantized Codes"]
    codes -->|Optional LM| compressed["Compressed Representation"]
    compressed -->|"model.decode()"| reconstructed["Reconstructed Audio"]
    
    subgraph "Encoding Process"
        enc1["SEANet Encoder"] -->|features| enc2["RVQ Quantization"]
    end
    
    subgraph "Decoding Process"
        dec1["RVQ Dequantization"] -->|features| dec2["SEANet Decoder"]
    end
    
    preprocessed --> enc1
    enc2 --> codes
    compressed --> dec1
    dec2 --> reconstructed
```

Notable implementation details:
- Audio is pre-processed to match the model's sample rate and channel count using `convert_audio()`
- The 48kHz model captures audio scale information during encoding for proper reconstruction
- Encoded frames are represented as lists of tuples containing codes and scale information

Sources: [README.md:170-183](), [encodec/utils.py]()

### 3.3. Residual Vector Quantization

The Residual Vector Quantization (RVQ) system is a core component that enables variable bit-rate encoding:

```mermaid
flowchart TD
    input["Input Features"] --> RVQ["ResidualVectorQuantizer"]
    
    subgraph "RVQ Internal Process"
        direction LR
        input1["Input"] --> q1["Quantizer 1"]
        q1 --> output1["Quantized 1"]
        output1 --> sub1["Subtract"]
        input1 --> sub1
        sub1 --> res1["Residual 1"]
        res1 --> q2["Quantizer 2"]
        q2 --> output2["Quantized 2"]
        output2 --> sub2["Subtract"]
        res1 --> sub2
        sub2 --> res2["Residual 2"]
        res2 --> qn["..."]
        qn --> outputn["Quantized N"]
    end
    
    RVQ --> codes["Quantized Codes"]
    bandwidth["Target Bandwidth"] -->|determines num codebooks| RVQ
    
    codes --> decode["Dequantizer"]
    decode --> output["Reconstructed Features"]
```

Key implementation details:
- The number of codebooks used is determined by the target bandwidth
- Bandwidth to codebook mapping:
  - 24kHz model: 1.5kbps (2 codebooks), 3kbps (4), 6kbps (8), 12kbps (16), 24kbps (32)
  - 48kHz model: 3kbps (2 codebooks), 6kbps (4), 12kbps (8), 24kbps (16)
- Each additional codebook encodes the residual error from previous codebooks

Sources: [README.md:166-169](), [encodec/quantization/rvq.py]()

## 4. Advanced Components

### 4.1. MS-STFT Discriminator

EnCodec includes a novel Multi-Scale Short-Time Fourier Transform (MS-STFT) discriminator that helps maintain audio quality during training:

```mermaid
flowchart LR
    audio["Input Audio"] --> stft1["STFT Scale 1"]
    audio --> stft2["STFT Scale 2"]
    audio --> stftn["STFT Scale N"]
    
    stft1 --> conv1["Convolutional Layers"]
    stft2 --> conv2["Convolutional Layers"]
    stftn --> convn["Convolutional Layers"]
    
    conv1 --> disc1["Discriminator Output 1"]
    conv2 --> disc2["Discriminator Output 2"]
    convn --> discn["Discriminator Output N"]
    
    disc1 --> loss["Adversarial Loss"]
    disc2 --> loss
    discn --> loss
```

The MS-STFT discriminator works in the frequency domain, analyzing the spectral characteristics of the audio at multiple scales to ensure perceptual quality.

Sources: [README.md:15](), [encodec/msstftd.py]()

### 4.2. Balancer

The balancer component helps stabilize the training process by dynamically adjusting the weights of different loss terms:

```mermaid
flowchart LR
    losses["Loss Terms"] --> balancer["Balancer"]
    target["Target Ratios"] --> balancer
    history["Loss History"] --> balancer
    balancer --> weights["Balanced Weights"]
    weights --> weighted["Weighted Losses"]
```

The balancer ensures that various competing objectives (reconstruction quality, perceptual quality, etc.) remain in appropriate balance during training.

Sources: [README.md:15](), [encodec/balancer.py]()

## 5. Distributed Training Support

EnCodec includes utilities for distributed training, though it does not use PyTorch's DistributedDataParallel (DDP) directly:

```mermaid
flowchart LR
    model["EncodecModel"] -->|trains with| distrib["encodec.distrib"]
    
    subgraph "Distributed Utilities"
        sync_buffer["sync_buffer()"]
        sync_grad["sync_grad()"]
        broadcast["broadcast()"]
    end
    
    distrib -->|contains| sync_buffer
    distrib -->|contains| sync_grad
    distrib -->|contains| broadcast
    
    sync_buffer -->|synchronizes| buffers["Model Buffers"]
    sync_grad -->|synchronizes| gradients["Gradients"]
    broadcast -->|distributes| tensors["Tensors"]
```

These utilities enable efficient multi-GPU training while avoiding the compatibility issues between DDP and the RVQ implementation.

Sources: [README.md:213-215](), [encodec/distrib.py]()

## 6. Language Model Integration

EnCodec supports further compression using an optional language model that can reduce the bit rate by up to 40% with no additional quality loss:

```mermaid
flowchart LR
    audio["Audio Input"] --> encoder["EnCodec Encoder"]
    encoder --> codes["Discrete Codes"]
    codes --> lm["Language Model"]
    lm --> prediction["Code Prediction"]
    prediction --> entropy["Entropy Coding"]
    entropy --> compressed["Compressed File"]
    
    compressed -->|Decompress| decoded_codes["Decoded Codes"]
    decoded_codes --> decoder["EnCodec Decoder"]
    decoder --> audio_output["Audio Output"]
```

The language model learns the statistical patterns in the quantized codes, enabling more efficient entropy coding.

Sources: [README.md:11-13](), [README.md:129]()

## 7. Technical Limitations and Considerations

### 7.1. Memory Usage

EnCodec processes entire audio files at once, which can lead to high memory usage for long files:

```mermaid
flowchart LR
    file["Long Audio File"] --> model["EnCodec Model"]
    model -->|High Memory Usage| error["Potential OOM Error"]
```

This limitation is by design and there is currently no built-in mechanism for chunking very long files.

Sources: [README.md:209-211]()

### 7.2. Compatibility with Distributed Training

```mermaid
flowchart LR
    ddp["PyTorch DDP"] -->|Incompatible| rvq["RVQ Implementation"]
    alternative["encodec.distrib"] -->|Recommended| training["Distributed Training"]
```

There are known issues with using PyTorch's DistributedDataParallel with the RVQ code. The recommended approach is to use the provided utilities in `encodec.distrib`.

Sources: [README.md:213-215]()

## 8. Dependencies and Requirements

EnCodec has the following core dependencies:

| Dependency | Purpose |
|------------|---------|
| Python 3.8+ | Runtime environment |
| PyTorch 1.11.0+ | Deep learning framework |
| torchaudio | Audio processing |
| numpy | Numerical computing |
| einops | Tensor operations |

The package officially supports macOS and mainstream Linux distributions, with limited support for Windows and no support for mobile platforms.

Sources: [README.md:87-98](), [setup.py:50]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [encodec/__main__.py](encodec/__main__.py)
- [encodec/utils.py](encodec/utils.py)

</details>



## Purpose and Scope

This page documents the audio processing capabilities and techniques implemented in the EnCodec neural audio codec. It covers how audio signals are loaded, converted, manipulated, and saved throughout the compression and decompression pipelines. This includes format conversions, channel handling, overlap-add techniques, and output processing.

For information on the compression algorithm itself, see [Compression Algorithm](#2.2). For details on model architecture, see [Models](#2.1).

## Audio Processing Overview

EnCodec implements several audio processing utilities that support its neural audio codec functionality. These utilities handle various aspects of audio manipulation required for effective compression and high-quality reconstruction.

```mermaid
flowchart TD
    A["Audio Input"] --> B["Format Conversion"]
    B --> C["Channel Adjustment"]
    B --> D["Sample Rate Conversion"]
    C --> E["Encoder Processing"]
    D --> E
    E --> F["Quantized Representation"]
    F --> G["Decoder Processing"]
    G --> H["Frame Recombination"]
    H --> I["Output Scaling/Clipping Control"]
    I --> J["Audio Output"]
```

Sources: [encodec/utils.py:79-92](), [encodec/utils.py:95-103](), [encodec/__main__.py:109-111]()

## Audio Format Conversion

EnCodec provides robust audio format conversion capabilities to ensure that input audio matches the requirements of the selected model.

### Channel Conversion

The system supports conversion between mono (1-channel) and stereo (2-channel) audio:

```mermaid
flowchart TD
    A["Input Audio"] --> B{"Target Channels?"}
    B -->|"Target = 1 (Mono)" | C["Average Channels<br>wav.mean(-2)"]
    B -->|"Target = 2<br>Source = 1" | D["Duplicate Channel<br>wav.expand()"]
    B -->|"Target = 2<br>Source = 2" | E["No Change"]
    C --> F["Converted Audio"]
    D --> F
    E --> F
```

The `convert_audio` function handles channel conversion with the following logic:
- If target is mono, average all input channels
- If target is stereo but input is mono, duplicate the mono channel
- If both input and target are stereo, no channel conversion is needed

Sources: [encodec/utils.py:79-92]()

### Sample Rate Conversion

EnCodec supports two primary sample rates:
- 24kHz for the mono model
- 48kHz for the high-quality stereo model

Sample rate conversion is performed using torchaudio's Resample transform, which resamples audio from any source sample rate to the target rate required by the model.

Sources: [encodec/utils.py:91](), [encodec/__main__.py:110]()

## Overlap-Add Processing

EnCodec implements a linear overlap-add algorithm for combining overlapping audio frames to create continuous output without artifacts at the boundaries.

```mermaid
flowchart LR
    A["Audio Frames"] --> B["Weight Calculation<br>(Triangle Shape)"]
    B --> C["Apply Weights to Frames"]
    C --> D["Sum Weighted Frames"]
    D --> E["Normalize by Weight Sum"]
    E --> F["Continuous Audio"]
    
    subgraph "Weight Function"
        G["Position in Frame"] --> H["w = 0.5 - |t - 0.5|"]
    end
```

The overlap-add process uses a triangular weighting function that:
1. Gives maximum weight to the center of each frame
2. Linearly decreases weight toward the frame boundaries
3. Ensures smooth transitions between adjacent frames

This technique is particularly important for the 48kHz model, which processes audio in 1-second chunks with 1% overlap.

Sources: [encodec/utils.py:17-56]()

## Audio Output Handling

### Saving Audio

The `save_audio` function handles saving processed audio to disk:

```mermaid
flowchart TD
    A["Audio Tensor"] --> B{"Rescale?"}
    B -->|"Yes" | C["Scale to Max Amplitude<br>of 0.99"]
    B -->|"No" | D["Clamp Values<br>between -0.99 and 0.99"]
    C --> E["Save as 16-bit PCM WAV"]
    D --> E
```

The function provides two approaches to handling potential clipping:
1. **Rescaling**: Automatically adjust amplitude to avoid clipping while preserving relative dynamics
2. **Clamping**: Hard limit values to between -0.99 and 0.99

Sources: [encodec/utils.py:95-103](), [encodec/__main__.py:92-94]()

### Clipping Prevention

EnCodec's command-line interface includes a dedicated check for potential clipping in output audio:

```mermaid
flowchart TD
    A["Decoded Audio"] --> B{"Check Max Amplitude"}
    B -->|"> 0.99" | C{"Rescale Option<br>Enabled?"}
    C -->|"Yes" | D["Rescale Audio"]
    C -->|"No" | E["Warning Message<br>About Clipping"]
    B -->|"≤ 0.99" | F["No Action Needed"]
    D --> G["Save Audio"]
    E --> G
    F --> G
```

When using the command-line interface, the `-r/--rescale` option can be specified to automatically rescale output audio to prevent clipping.

Sources: [encodec/__main__.py:68-77](), [encodec/__main__.py:93](), [encodec/__main__.py:118-119]()

## Audio Processing in Compression Pipeline

The audio processing flow in the full compression/decompression pipeline:

```mermaid
flowchart LR
    A["Input WAV"] --> B["torchaudio.load()"]
    B --> C["convert_audio()"]
    C --> D["EnCodec Model"]
    D --> E["Compressed Representation"]
    
    E --> F["Decoder"]
    F --> G["Reconstructed Audio"]
    G --> H["check_clipping()"]
    H --> I["save_audio()"]
    I --> J["Output WAV"]
```

The pipeline consists of these key audio processing steps:
1. **Loading**: Audio is loaded using torchaudio's load function
2. **Conversion**: Audio is converted to the appropriate format for the model (sample rate, channels)
3. **Compression**: The model encodes and quantizes the audio
4. **Decompression**: The quantized representation is decoded back to audio
5. **Output Processing**: Clipping is checked and handled before saving

Sources: [encodec/__main__.py:109-119]()

## Implementation Details

### Audio Tensor Format

Throughout the EnCodec system, audio is represented as PyTorch tensors with the following dimensions:
- For mono audio: `[1, length]` or `[batch_size, 1, length]`
- For stereo audio: `[2, length]` or `[batch_size, 2, length]`

The channel dimension is always the second-to-last dimension, with time as the last dimension.

Sources: [encodec/utils.py:80-82]()

### Audio Quality Considerations

EnCodec's audio processing is designed to preserve audio quality while achieving compression. Key quality considerations include:
1. **Proper channel handling**: Preserving stereo information when available
2. **Sample rate conversion**: High-quality resampling for different target rates
3. **Frame overlap**: Using overlap-add to prevent frame boundary artifacts
4. **Clipping prevention**: Options for rescaling to avoid distortion

Sources: [encodec/utils.py:79-92](), [encodec/utils.py:95-103](), [encodec/__main__.py:68-77]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [encodec/distrib.py](encodec/distrib.py)

</details>



This document describes the distributed training capabilities implemented in EnCodec. It covers the utilities provided for training neural audio codec models across multiple GPUs or machines, how these components work together, and their integration with PyTorch's distributed functionality.

For information about the overall system architecture, see [System Architecture](#2).

## Overview of Distributed Training Utilities

EnCodec provides a set of lightweight utilities for distributed training built on top of PyTorch's distributed communication primitives. These utilities are implemented in the `encodec/distrib.py` file and handle common distributed operations such as:

- Process identification and coordination
- Tensor operations across processes
- Gradient and buffer synchronization
- Metric aggregation

The implementation offers a simpler alternative to PyTorch's DistributedDataParallel for specific use cases in audio model training.

Sources: [encodec/distrib.py:7-8]()

## Distributed Training Architecture

The distributed training system in EnCodec follows a data-parallel approach with synchronous updates:

```mermaid
graph TD
    subgraph "EnCodec Distributed Training"
        A["PyTorch Distributed"] --> B["EnCodec Distributed Utilities"]
        B --> C["Process Identification"]
        B --> D["Tensor Operations"]
        B --> E["Model Synchronization"]
        B --> F["Metric Handling"]
        
        C --> C1["rank()"]
        C --> C2["world_size()"]
        C --> C3["is_distributed()"]
        
        D --> D1["all_reduce()"]
        D --> D2["broadcast_tensors()"]
        
        E --> E1["sync_buffer()"]
        E --> E2["sync_grad()"]
        
        F --> F1["average_metrics()"]
        
        B ----> G["EnCodec Training Process"]
    end
```

This architecture allows EnCodec to efficiently scale training across multiple GPUs and machines while maintaining model consistency.

Sources: [encodec/distrib.py:7-125]()

## Process Identification Utilities

EnCodec provides functions to identify processes in a distributed training setup:

- `rank()`: Returns the rank (ID) of the current process. Returns 0 if distributed training is not initialized.
- `world_size()`: Returns the total number of processes. Returns 1 if distributed training is not initialized.
- `is_distributed()`: Checks if training is distributed (world size > 1).

These functions serve as building blocks for other distributed operations.

```python
def rank():
    if torch.distributed.is_initialized():
        return torch.distributed.get_rank()
    else:
        return 0

def world_size():
    if torch.distributed.is_initialized():
        return torch.distributed.get_world_size()
    else:
        return 1

def is_distributed():
    return world_size() > 1
```

Sources: [encodec/distrib.py:14-29]()

## Tensor Operations

The following utilities handle tensor operations across multiple processes:

### All-Reduce

The `all_reduce()` function performs an all-reduce operation on a tensor across all processes. By default, it sums the tensor values:

```python
def all_reduce(tensor: torch.Tensor, op=torch.distributed.ReduceOp.SUM):
    if is_distributed():
        return torch.distributed.all_reduce(tensor, op)
```

This operation is fundamental for gradient synchronization during training.

Sources: [encodec/distrib.py:32-34]()

### Tensor Broadcasting

The `broadcast_tensors()` function broadcasts tensors from a source process to all workers:

```python
def broadcast_tensors(tensors: tp.Iterable[torch.Tensor], src: int = 0):
    """Broadcast the tensors from the given parameters to all workers.
    This can be used to ensure that all workers have the same model to start with.
    """
    if not is_distributed():
        return
    tensors = [tensor for tensor in tensors if _is_complex_or_float(tensor)]
    _check_number_of_params(tensors)
    handles = []
    for tensor in tensors:
        handle = torch.distributed.broadcast(tensor.data, src=src, async_op=True)
        handles.append(handle)
    for handle in handles:
        handle.wait()
```

This function is typically used to ensure all workers start with identical model parameters.

Sources: [encodec/distrib.py:55-68]()

## Model Synchronization

EnCodec provides utilities for synchronizing model parameters and buffers across processes:

### Buffer Synchronization

The `sync_buffer()` function synchronizes model buffers (e.g., running means and variances in batch normalization layers):

```python
def sync_buffer(buffers, average=True):
    """
    Sync grad for buffers. If average is False, broadcast instead of averaging.
    """
    if not is_distributed():
        return
    handles = []
    for buffer in buffers:
        if torch.is_floating_point(buffer.data):
            if average:
                handle = torch.distributed.all_reduce(
                    buffer.data, op=torch.distributed.ReduceOp.SUM, async_op=True)
            else:
                handle = torch.distributed.broadcast(
                    buffer.data, src=0, async_op=True)
            handles.append((buffer, handle))
    for buffer, handle in handles:
        handle.wait()
        if average:
            buffer.data /= world_size
```

This function allows for either averaging buffers across processes or broadcasting them from a source process.

Sources: [encodec/distrib.py:71-90]()

### Gradient Synchronization

The `sync_grad()` function provides a simpler alternative to DistributedDataParallel for gradient synchronization:

```python
def sync_grad(params):
    """
    Simpler alternative to DistributedDataParallel, that doesn't rely
    on any black magic. For simple models it can also be as fast.
    Just call this on your model parameters after the call to backward!
    """
    if not is_distributed():
        return
    handles = []
    for p in params:
        if p.grad is not None:
            handle = torch.distributed.all_reduce(
                p.grad.data, op=torch.distributed.ReduceOp.SUM, async_op=True)
            handles.append((p, handle))
    for p, handle in handles:
        handle.wait()
        p.grad.data /= world_size()
```

This function should be called after the backward pass to ensure gradients are synchronized across all processes before parameter updates.

Sources: [encodec/distrib.py:93-109]()

## Metric Handling

EnCodec provides a utility for aggregating metrics across processes:

```python
def average_metrics(metrics: tp.Dict[str, float], count=1.):
    """Average a dictionary of metrics across all workers, using the optional
    `count` as unnormalized weight.
    """
    if not is_distributed():
        return metrics
    keys, values = zip(*metrics.items())
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    tensor = torch.tensor(list(values) + [1], device=device, dtype=torch.float32)
    tensor *= count
    all_reduce(tensor)
    averaged = (tensor[:-1] / tensor[-1]).cpu().tolist()
    return dict(zip(keys, averaged))
```

This function averages a dictionary of metrics across all workers, which is useful for logging and evaluation during distributed training.

Sources: [encodec/distrib.py:112-124]()

## Distributed Training Process Flow

The following diagram illustrates the typical flow of distributed training in EnCodec:

```mermaid
sequenceDiagram
    participant "Worker 1" as W1
    participant "Worker 2" as W2
    participant "Worker N" as WN
    
    Note over W1, WN: Initialize distributed environment
    
    W1->>W1: Initialize model
    W2->>W2: Initialize model
    WN->>WN: Initialize model
    
    W1->>W2: broadcast_tensors() - Ensure identical model start
    W1->>WN: broadcast_tensors() - Ensure identical model start
    
    loop Training Loop
        W1->>W1: Process batch 1
        W2->>W2: Process batch 2
        WN->>WN: Process batch N
        
        W1->>W1: Forward pass & loss computation
        W2->>W2: Forward pass & loss computation
        WN->>WN: Forward pass & loss computation
        
        W1->>W1: Backward pass
        W2->>W2: Backward pass
        WN->>WN: Backward pass
        
        Note over W1, WN: sync_grad() - Gradient synchronization
        W1<->>W2: All-reduce gradients
        W1<->>WN: All-reduce gradients
        
        W1->>W1: Update parameters
        W2->>W2: Update parameters
        WN->>WN: Update parameters
        
        Note over W1, WN: sync_buffer() - Periodic buffer synchronization
        
        W1->>W1: Compute metrics
        W2->>W2: Compute metrics
        WN->>WN: Compute metrics
        
        Note over W1, WN: average_metrics() - Metric aggregation
        
        W1->>W1: Log averaged metrics
    end
```

This diagram shows how workers process different batches in parallel while maintaining model consistency through gradient and buffer synchronization.

Sources: [encodec/distrib.py:14-124]()

## Relationship to Code Components

The following diagram shows how the distributed training utilities integrate with the EnCodec codebase:

```mermaid
graph TD
    subgraph "PyTorch Framework"
        P["torch.distributed"]
    end
    
    subgraph "EnCodec System"
        E["EnCodec Models"]
        D["encodec/distrib.py"]
        T["Training Loop"]
        
        D --> D1["Process Identification<br>rank()<br>world_size()<br>is_distributed()"]
        D --> D2["Tensor Operations<br>all_reduce()<br>broadcast_tensors()"]
        D --> D3["Model Synchronization<br>sync_buffer()<br>sync_grad()"]
        D --> D4["Metric Handling<br>average_metrics()"]
    end
    
    P --> D
    D1 --> T
    D2 --> T
    D3 --> T
    D4 --> T
    T --> E
```

This diagram illustrates how the distributed training utilities in `encodec/distrib.py` build upon PyTorch's distributed functionality and integrate with the EnCodec training process.

Sources: [encodec/distrib.py:7-125]()

## Usage Example

To use distributed training with EnCodec, you would typically:

1. Initialize the distributed environment using PyTorch's distributed functionality
2. Create model instances on each worker
3. Use the provided utilities during training

Here's a simplified example of how these utilities might be integrated into a training loop:

```python
# Initialize model
model = EncodecModel()

# Broadcast initial model parameters to ensure consistency
broadcast_tensors(model.parameters())

# Training loop
for batch in dataloader:
    # Forward pass
    outputs = model(batch)
    loss = compute_loss(outputs, batch)
    
    # Backward pass
    loss.backward()
    
    # Synchronize gradients across workers
    sync_grad(model.parameters())
    
    # Update model parameters
    optimizer.step()
    optimizer.zero_grad()
    
    # Periodically synchronize model buffers
    if step % buffer_sync_interval == 0:
        sync_buffer(model.buffers())
    
    # Compute and log metrics
    metrics = compute_metrics(outputs, batch)
    averaged_metrics = average_metrics(metrics, batch.size(0))
    log_metrics(averaged_metrics)
```

This example demonstrates the key integration points for distributed training in EnCodec.

Sources: [encodec/distrib.py:55-124]()

## Summary

EnCodec's distributed training utilities provide a lightweight and flexible approach to training neural audio codec models across multiple GPUs or machines. The utilities handle process identification, tensor operations, model synchronization, and metric aggregation, enabling efficient distributed training with minimal overhead.

These utilities are designed to integrate seamlessly with PyTorch's distributed functionality while providing simplifications that are well-suited for audio model training tasks.

Sources: [encodec/distrib.py:7-125]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [setup.py](setup.py)

</details>



This document provides a detailed overview of the EnCodec package organization, explaining how the different modules and components are structured within the codebase. For information about the high-level system architecture, see [System Architecture](#2), and for implementation details of specific components, refer to their respective technical documentation pages.

## Overview of Package Organization

EnCodec follows a modular organization pattern with specialized subpackages for different functional components. This design allows for clean separation of concerns and easier maintenance.

```mermaid
graph TD
    A["encodec<br>(Root Package)"] --> B["Core Components"]
    A --> C["Utilities"]
    A --> D["Entry Points"]
    
    B --> E["encodec.model<br>(Model Definitions)"]
    B --> F["encodec.modules<br>(Neural Network Blocks)"]
    B --> G["encodec.quantization<br>(Vector Quantization)"]
    B --> H["encodec.msstftd<br>(Multi-Scale STFT Discriminator)"]
    B --> I["encodec.balancer<br>(Training Balancer)"]
    
    F --> F1["encodec.modules.seanet<br>(SEANet Architecture)"]
    G --> G1["encodec.quantization.ac<br>(Arithmetic Coding)"]
    
    C --> J["encodec.utils<br>(Utility Functions)"]
    C --> K["encodec.distrib<br>(Distributed Training)"]
    C --> L["encodec.compress<br>(Compression API)"]
    C --> M["encodec.binary<br>(Binary Data Handling)"]
    
    D --> N["encodec.__main__<br>(CLI Entry Point)"]
```

Sources: [setup.py:45-47](), [Makefile:8-15]()

## Core Packages and Modules

The following table outlines the primary packages and modules in the EnCodec codebase:

| Package/Module | Description | Key Components |
|----------------|-------------|----------------|
| `encodec.model` | Core model implementation | `EncodecModel`, model factory methods |
| `encodec.modules` | Neural network building blocks | Convolution modules, LSTM units |
| `encodec.modules.seanet` | SEANet architecture | Encoder/decoder architecture components |
| `encodec.quantization` | Vector quantization implementation | RVQ, codebook management |
| `encodec.quantization.ac` | Arithmetic coding | Entropy coding for compressed representation |
| `encodec.msstftd` | Multi-Scale STFT Discriminator | Audio quality enhancement during training |
| `encodec.balancer` | Training stability component | Loss balancing functionality |
| `encodec.utils` | Utility functions | Audio processing, model helpers |
| `encodec.distrib` | Distributed training support | Distribution utilities |
| `encodec.compress` | Compression API | High-level compression functions |
| `encodec.binary` | Binary data handling | Serialization/deserialization |
| `encodec.__main__` | Command-line interface | CLI implementation |

Sources: [Makefile:8-15](), [setup.py:45-47]()

## Module Relationship to Functional Components

The diagram below shows how the package structure maps to the functional components of the EnCodec system:

```mermaid
flowchart LR
    subgraph "User Interfaces"
        A1["Command Line<br>encodec.__main__"]
        A2["Python API<br>encodec.compress"]
    end
    
    subgraph "EnCodec Core"
        B1["Model Definition<br>encodec.model"]
        B2["Neural Architecture<br>encodec.modules.seanet"]
        B3["Quantization<br>encodec.quantization"]
        B4["Arithmetic Coding<br>encodec.quantization.ac"]
        B5["Discriminator<br>encodec.msstftd"]
        B6["Training Balancer<br>encodec.balancer"]
    end
    
    subgraph "Utilities"
        C1["Audio Processing<br>encodec.utils"]
        C2["Distributed Training<br>encodec.distrib"]
        C3["Binary Data<br>encodec.binary"]
    end
    
    A1 --> B1
    A2 --> B1
    B1 --> B2
    B1 --> B3
    B3 --> B4
    B1 --> B5
    B5 --> B6
    
    A1 --> C1
    A2 --> C1
    B1 --> C1
    B1 --> C2
    A1 --> C3
    A2 --> C3
```

Sources: [setup.py:45-47](), [Makefile:8-15]()

## Package Dependencies

EnCodec has several external dependencies that are crucial for its operation:

```mermaid
graph TD
    A["encodec"] --> B["torch<br>(Deep Learning)"]
    A --> C["torchaudio<br>(Audio Processing)"]
    A --> D["numpy<br>(Numerical Operations)"]
    A --> E["einops<br>(Tensor Manipulation)"]
    
    subgraph "Development Dependencies"
        F["flake8<br>(Linting)"]
        G["mypy<br>(Type Checking)"]
        H["pdoc3<br>(Documentation)"]
    end
    
    A -.-> F
    A -.-> G
    A -.-> H
```

Sources: [setup.py:48-50]()

## Entry Points and CLI Structure

The command-line interface is defined as an entry point in the package setup:

```mermaid
graph LR
    A["$ encodec command"] --> B["encodec.__main__.main()"]
    
    B --> C["Compression<br>encodec.compress"]
    B --> D["Decompression<br>encodec.compress"]
    
    C --> E["Model Loading<br>encodec.model"]
    D --> E
    
    E --> F["Binary Serialization<br>encodec.binary"]
    
    C --> G["Audio Processing<br>encodec.utils"]
    D --> G
```

The main CLI functionality allows for compression and decompression of audio files with various quality options and model configurations.

Sources: [setup.py:52-54](), [Makefile:16-21]()

## File Organization

The package also includes additional files for package management and testing:

| File | Purpose |
|------|---------|
| `setup.py` | Package installation configuration |
| `MANIFEST.in` | Package manifest for distribution |
| `Makefile` | Development and testing automation |
| `test_24k.wav`, `test_48k.wav` | Test audio files |
| `LICENSE` | License information |
| `README.md` | Project documentation |
| `encodec/py.typed` | Type hint marker for mypy |

Sources: [setup.py:1-62](), [MANIFEST.in:1-10](), [Makefile:1-35]()

## Code to Feature Mapping

This diagram maps specific modules in the codebase to the features they implement:

```mermaid
graph LR
    subgraph "Audio Compression Features"
        A1["24kHz Mono Model"]
        A2["48kHz Stereo Model"]
        A3["Bandwidth Selection"]
        A4["Entropy Coding"]
    end
    
    subgraph "Code Modules"
        B1["encodec.model.EncodecModel"]
        B2["encodec.modules.seanet.SEANetEncoder/Decoder"]
        B3["encodec.quantization.ResidualVectorQuantizer"]
        B4["encodec.quantization.ac.ArithmeticCoder"]
        B5["encodec.compress.compress/decompress"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B3
    A4 --> B4
    
    B1 --> B2
    B1 --> B3
    B3 --> B4
    B1 --> B5
```

Sources: [Makefile:8-15](), [setup.py:45-47]()

## Development Tools and Testing

EnCodec includes a comprehensive test suite and development tools:

```mermaid
graph TD
    A["make"] --> B["make linter"]
    A --> C["make tests"]
    A --> D["make docs"]
    A --> E["make dist"]
    
    B --> F["flake8 encodec"]
    B --> G["mypy encodec"]
    
    C --> H["Module Tests<br>(encodec.**)"]
    C --> I["CLI Tests<br>(Compression/Decompression)"]
    
    D --> J["pdoc3 Documentation"]
    
    E --> K["Python Package Distribution"]
```

The testing framework ensures that all components work correctly individually and together through end-to-end tests.

Sources: [Makefile:1-35]()

## Conclusion

The EnCodec package follows a modular design with clear separation of concerns. The core components (model, modules, quantization) implement the neural audio codec functionality, while utility modules provide supporting features. The command-line interface and compression API offer easy access to the codec's capabilities.

This organization allows for maintainable development and clear interfaces between components. For more information on how to use these components, refer to the [Usage Guide](#3).

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)

</details>



This guide provides information for developers who want to contribute to or modify the EnCodec neural audio codec. It covers the development workflow, building and testing procedures, and guidelines for contributing to the project. For version history information, see [Version History](#5.1). For detailed building and testing instructions, see [Building and Testing](#5.2). For bug reporting guidelines, see [Bug Reporting](#5.3).

## Development Environment Setup

To begin developing for EnCodec, you'll need to set up an appropriate development environment with the necessary dependencies and tools.

### Prerequisites

- Python 3.7 or higher
- Git
- pip and venv (for creating virtual environments)
- flake8 and mypy (for linting)
- pdoc3 (for documentation generation)

### Setting Up Your Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/facebookresearch/encodec.git
   cd encodec
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv env
   source env/bin/activate  # On Windows: env\Scripts\activate
   ```

3. Install dependencies and development tools:
   ```bash
   pip install -e .
   pip install flake8 mypy pdoc3
   ```

Sources: [Makefile:5-6](), [CONTRIBUTING.md:1-9]()

## Development Workflow

The diagram below illustrates the typical development workflow for contributing to EnCodec:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Feature Branch"]
    C --> D["Make Code Changes"]
    D --> E["Run Linters"]
    E --> F["Run Tests"]
    F --> G{Tests Pass?}
    G -->|No| D
    G -->|Yes| H["Update Documentation"]
    H --> I["Create Pull Request"]
    I --> J["Complete CLA"]
    J --> K["Address Review Feedback"]
    K --> L["Merge to Main"]
    
    style A stroke-width:2px
    style L stroke-width:2px
```

Sources: [CONTRIBUTING.md:5-15]()

## Code Structure and Organization

The EnCodec codebase is organized into several modules, each with a specific responsibility in the audio compression and decompression pipeline.

```mermaid
graph TD
    A["encodec Package"] --> B["encodec.model"]
    A --> C["encodec.modules"]
    A --> D["encodec.quantization"]
    A --> E["encodec.msstftd"]
    A --> F["encodec.balancer"]
    A --> G["encodec.utils"]
    A --> H["encodec.distrib"]
    A --> I["encodec.__main__"]
    
    C --> C1["encodec.modules.seanet"]
    D --> D1["encodec.quantization.ac"]
    
    B -->|"implements"| J["EncodecModel"]
    C1 -->|"implements"| K["SEANetEncoder/Decoder"]
    D -->|"implements"| L["ResidualVectorQuantizer"]
    E -->|"implements"| M["MultiScaleSTFTDiscriminator"]
    F -->|"implements"| N["Balancer"]
    H -->|"implements"| O["DistributedTraining"]
    I -->|"implements"| P["CLI Interface"]
```

### Key Code Entities

| Module | Primary Classes/Functions | Responsibility |
|--------|---------------------------|----------------|
| `encodec.model` | `EncodecModel` | Main model implementation, encoder-decoder architecture |
| `encodec.modules.seanet` | `SEANetEncoder`, `SEANetDecoder` | Audio encoder and decoder neural networks |
| `encodec.quantization` | `ResidualVectorQuantizer` | Vector quantization for audio compression |
| `encodec.msstftd` | `MultiScaleSTFTDiscriminator` | Discriminator for model training |
| `encodec.balancer` | `Balancer` | Balances various loss components during training |
| `encodec.__main__` | Command-line interface | Handles CLI commands for compression/decompression |

Sources: [Makefile:8-15]()

## Building and Testing

EnCodec uses a Makefile to standardize build and test operations. Below are the key commands available for development:

### Build and Test Commands

```mermaid
flowchart LR
    A["make linter"] -->|"runs flake8 & mypy"| B["Code Quality Check"]
    C["make tests"] -->|"runs unit tests & integration tests"| D["Test Verification"]
    E["make docs"] -->|"generates HTML documentation"| F["Documentation Build"]
    G["make dist"] -->|"creates distribution package"| H["Package Creation"]
    I["make all"] -->|"runs linter, tests, docs, dist"| J["Complete Build"]
    K["make live"] -->|"serves docs via HTTP"| L["Live Documentation"]
```

### Running Tests

The test suite verifies both individual components and end-to-end functionality:

1. Module tests check individual components:
   ```bash
   python -m encodec.binary
   python -m encodec.compress
   python -m encodec.model
   # etc.
   ```

2. Integration tests verify compression and decompression with both models:
   ```bash
   # Test 24kHz model
   python -m encodec test_24k.wav test_24k.ecdc -f
   python -m encodec test_24k.ecdc test_24k_decompressed.wav -f
   
   # Test 48kHz model
   python -m encodec test_48k.wav test_48k.ecdc -f -q
   python -m encodec test_48k.ecdc test_48k_decompressed.wav -f -q
   ```

To run all tests at once:
```bash
make tests
```

Sources: [Makefile:8-21]()

## Documentation

Documentation is built using pdoc3, which generates HTML documentation from docstrings.

### Generating Documentation

```bash
make docs  # Generates HTML documentation in the docs/ directory
make live  # Serves documentation via HTTP for live viewing
```

When contributing, ensure that all new code includes proper docstrings that explain:
- Purpose of the function/class
- Parameters and their types
- Return values
- Exceptions that might be raised
- Usage examples where applicable

Sources: [Makefile:23-24](), [Makefile:32-33]()

## Contribution Guidelines

EnCodec is an implementation of a research paper, so the maintainers accept primarily bug fixes rather than new features.

### Pull Request Process

1. Fork the repository and create your branch from `main`
2. Make your changes following the code style guidelines
3. Add tests for any new functionality
4. Update documentation as necessary
5. Ensure all tests pass by running `make tests`
6. Submit your pull request
7. Complete the Contributor License Agreement (CLA)

### Code Style and Quality

All contributions should adhere to the project's coding standards:

- Follow PEP 8 style guidelines for Python code
- Use type hints wherever possible for better code readability
- Run `make linter` to verify your code meets style requirements
- Write docstrings for all public functions and classes

Sources: [CONTRIBUTING.md:5-15](), [Makefile:5-6]()

## Building Distribution Packages

To build a distribution package:

```bash
make dist
```

This command will generate HTML documentation and create a source distribution package in the `dist/` directory.

Sources: [Makefile:26-27]()

## Debugging Tools and Tips

When developing or debugging EnCodec, consider these tips:

1. **Modular Testing**: Use the individual module tests to isolate issues:
   ```bash
   python -m encodec.model  # Test just the model module
   ```

2. **Audio Processing Verification**: 
   - Check the audio quality after compression/decompression
   - Examine the number of codebooks used for different bandwidth targets

3. **Environment Cleanup**:
   ```bash
   make clean  # Removes generated docs, distribution files, and egg info
   ```

Sources: [Makefile:29-30]()

## Development Workflow Diagram

```mermaid
graph TD
    A["Development Tasks"] --> B["Code Changes"]
    A --> C["Testing"]
    A --> D["Documentation"]
    
    B --> B1["Edit Source Files"]
    B --> B2["Run Linter"]
    B --> B3["Fix Style Issues"]
    
    C --> C1["Run Unit Tests"]
    C --> C2["Run Integration Tests"]
    C --> C3["Verify Audio Quality"]
    
    D --> D1["Update Docstrings"]
    D --> D2["Generate HTML Docs"]
    D --> D3["Verify Documentation"]
    
    B1 --> E["Contribution Ready"]
    C3 --> E
    D3 --> E
    
    E --> F["Create Pull Request"]
```

Sources: [Makefile:1-35](), [CONTRIBUTING.md:5-15]()

## EnCodec Development to Code Entity Mapping

```mermaid
graph LR
    A["Development Activities"] --> B["Quality Assurance"]
    A --> C["Feature Development"]
    A --> D["Documentation"]
    
    B --> B1["make linter"]
    B --> B2["make tests"]
    
    C --> C1["encodec.model.EncodecModel"]
    C --> C2["encodec.modules.seanet"]
    C --> C3["encodec.quantization.ResidualVectorQuantizer"]
    
    D --> D1["make docs"]
    D --> D2["make live"]
    
    B1 -->|"uses"| B11["flake8"]
    B1 -->|"uses"| B12["mypy"]
    
    B2 -->|"tests"| B21["encodec.binary"]
    B2 -->|"tests"| B22["encodec.compress"]
    B2 -->|"tests"| B23["encodec.model"]
    B2 -->|"tests"| B24["encodec.modules.seanet"]
    B2 -->|"tests"| B25["encodec.msstftd"]
    B2 -->|"tests"| B26["encodec.quantization.ac"]
    B2 -->|"tests"| B27["encodec.balancer"]
```

Sources: [Makefile:5-15]()

## Conclusion

This development guide provides the essential information needed to contribute to the EnCodec project. By following these guidelines and using the provided tools, you can ensure that your contributions maintain the high quality standards of the project.

Remember that EnCodec is primarily a research implementation, so focus on bug fixes rather than extensive feature additions. All contributions should be thoroughly tested and well-documented.

---

# Page: Version History

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This document tracks the evolution of the EnCodec neural audio codec through its various releases. It details the changes, improvements, and bug fixes implemented across different versions. For information about building and testing EnCodec, see [Building and Testing](#5.2), and for reporting issues in the current version, see [Bug Reporting](#5.3).

## Versioning Scheme

EnCodec follows a semantic versioning scheme (MAJOR.MINOR.PATCH), with alpha and beta releases indicated by an additional suffix:

- **MAJOR**: Incremented for incompatible API changes
- **MINOR**: Incremented for backward-compatible functionality additions
- **PATCH**: Incremented for backward-compatible bug fixes
- **Alpha/Beta**: Indicated by "aN" or "bN" suffix (e.g., 0.1.2a1)

## Release Timeline

```mermaid
timeline
    title EnCodec Version Release Timeline
    section 2022
        October 25 : "v0.1.0" : "Initial release"
        October 25 : "v0.1.1" : "Warning fix"
    section Under Development
        Future : "v0.1.2a1" : "Balancer & bug fixes"
```

Sources: [CHANGELOG.md:1-25]()

## Version Details

### Version 0.1.2a1 (Unreleased)

This alpha release contains several significant improvements and bug fixes:

1. **Balancer Integration**: Added the `balancer` component for reference implementation. The balancer helps improve training stability as described in the [Balancer](#2.3) documentation.

2. **Windows Compatibility Fix**: Resolved compatibility issues with Windows by converting `Path` objects to strings before passing them to torchaudio functions. This addresses [issue #13](https://github.com/facebookresearch/encodec/issues/13) reported in the repository.

3. **Audio Conversion Fix**: Fixed a bug in the audio conversion functionality that was causing issues with tensor shapes in the format `[*, C, T]`.

4. **Frame Calculation Fix**: Corrected the order of operations when evaluating the number of frames, resolving a calculation error reported by user chenjiasheng.

Sources: [CHANGELOG.md:7-17]()

### Version 0.1.1 (October 25, 2022)

This minor release focused on improving the user experience:

- Removed an unnecessary warning that appeared when using the `-r` (decode) option in the command-line interface.

Sources: [CHANGELOG.md:18-20]()

### Version 0.1.0 (October 25, 2022)

The initial public release of EnCodec, introducing:

1. **Core Neural Audio Codec**: A state-of-the-art neural audio compression system.
2. **Dual Model Architecture**: 
   - 24kHz causal model for monophonic audio
   - 48kHz non-causal model for stereophonic audio
3. **Flexible Compression Rates**: Support for bandwidths from 1.5 to 24 kbps.
4. **Multiple User Interfaces**: Command-line, Python API, and Hugging Face integration.

Sources: [CHANGELOG.md:22-24]()

## Version Feature Comparison

The following table summarizes the key features and fixes in each EnCodec version:

| Version | Release Date | Key Features/Changes | Notable Bug Fixes |
|---------|--------------|----------------------|-------------------|
| 0.1.2a1 | Unreleased   | Balancer component reference implementation | Windows compatibility fix, audio conversion with shapes [*, C, T], frame calculation correction |
| 0.1.1   | 2022-10-25   | No new features      | Removed unnecessary warning with `-r` option |
| 0.1.0   | 2022-10-25   | Initial dual-model architecture, RVQ compression, multiple interfaces | N/A (Initial release) |

Sources: [CHANGELOG.md:1-25]()

## Component Addition Timeline

```mermaid
graph TD
    subgraph "Component Evolution"
        v010["v0.1.0 (Initial Release)"]
        v011["v0.1.1"]
        v012a1["v0.1.2a1 (Unreleased)"]
        
        v010 -->|"Core Components"| ec1["EncodecModel"]
        v010 -->|"Core Components"| rvq["ResidualVectorQuantizer"]
        v010 -->|"Core Components"| msstftd["MS-STFT Discriminator"]
        v010 -->|"Interfaces"| cli["Command Line Interface"]
        v010 -->|"Interfaces"| api["Python API"]
        v010 -->|"Interfaces"| hf["Hugging Face Integration"]
        
        v011 -->|"Improved"| cli
        
        v012a1 -->|"Added"| balancer["Balancer"]
        v012a1 -->|"Fixed"| win["Windows Compatibility"]
        v012a1 -->|"Fixed"| convert["Audio Conversion"]
        v012a1 -->|"Fixed"| frames["Frame Calculation"]
    end
```

Sources: [CHANGELOG.md:1-25]()

The version history demonstrates EnCodec's ongoing development, with initial focus on core functionality followed by refinements in stability, compatibility, and usability. The project maintains backward compatibility while addressing issues and expanding capabilities.

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)

</details>



This document explains how to build, test, and validate the EnCodec neural audio codec package. It covers local development processes including running tests, using linters for code quality, generating documentation, and creating distribution packages. For installation instructions for end users, refer to [Installation](#1.1).

## 1. Build System Overview

EnCodec uses a Makefile-based build system to manage common development tasks. This provides a consistent interface for running tests, checking code quality, generating documentation, and creating distribution packages.

```mermaid
flowchart TD
    A["make"] --> B["make default"]
    A --> C["make all"]
    A --> D["make linter"]
    A --> E["make tests"]
    A --> F["make docs"]
    A --> G["make dist"]
    A --> H["make clean"]
    A --> I["make live"]
    
    B --> D
    B --> E
    
    C --> D
    C --> E
    C --> F
    C --> G
    
    G --> F
```

The main Makefile targets are:

| Target  | Description |
|---------|-------------|
| `default` | Runs linters and tests (default when running `make`) |
| `all` | Runs linter, tests, builds documentation and distribution package |
| `linter` | Runs code quality checks using flake8 and mypy |
| `tests` | Runs all unit tests and integration tests |
| `docs` | Generates HTML documentation using pdoc3 |
| `dist` | Creates distribution package (depends on docs) |
| `clean` | Removes generated files (docs, dist, etc.) |
| `live` | Starts a local server to view documentation |

Sources: [Makefile:1-35]()

## 2. Setting Up the Development Environment

To set up a development environment for EnCodec, install the package with development dependencies:

```bash
# Install package with development dependencies
pip install -e '.[dev]'
```

The `[dev]` extra includes all the dependencies needed for development, including:
- Testing tools
- Linting tools (flake8, mypy)
- Documentation tools (pdoc3)

The development dependencies are specified in the setup.py file and include packages necessary for code quality checks, testing, and documentation generation.

Sources: [.github/workflows/tests.yml:17-20](), [.github/workflows/linter.yml:17-20](), [.github/workflows/documentation.yml:15-19]()

## 3. Testing Framework

EnCodec's testing framework consists of module tests and integration tests that verify the functionality of the system components.

```mermaid
flowchart TD
    A["Testing Framework"] --> B["Module Tests"]
    A --> C["Integration Tests"]
    
    B --> D["encodec.binary"]
    B --> E["encodec.compress"]
    B --> F["encodec.model"]
    B --> G["encodec.modules.seanet"]
    B --> H["encodec.msstftd"]
    B --> I["encodec.quantization.ac"]
    B --> J["encodec.balancer"]
    
    C --> K["24kHz Compression Test"]
    C --> L["48kHz Compression Test"]
    
    K --> M["Compress WAV to ECDC"]
    K --> N["Decompress ECDC to WAV"]
    
    L --> O["Compress WAV to ECDC (HQ)"]
    L --> P["Decompress ECDC to WAV (HQ)"]
```

### 3.1 Running Tests

To run all tests, use the `make tests` command, which executes:

1. Module tests that validate individual components:
   - Binary format handling (`encodec.binary`)
   - Compression utility (`encodec.compress`)
   - Model architecture (`encodec.model`)
   - SEANet implementation (`encodec.modules.seanet`)
   - MS-STFT Discriminator (`encodec.msstftd`)
   - Arithmetic coding (`encodec.quantization.ac`)
   - Balancer module (`encodec.balancer`)

2. Integration tests that verify end-to-end functionality:
   - 24kHz audio compression and decompression
   - 48kHz high-quality audio compression and decompression

These tests ensure that both the individual components and the full system work correctly.

Sources: [Makefile:8-21]()

### 3.2 Test Files

The integration tests use sample WAV files (`test_24k.wav` and `test_48k.wav`) to verify the compression and decompression process. The tests create temporary files with `.ecdc` extension (EnCodec's compressed format) and then decompress them back to WAV files to validate the entire pipeline.

Sources: [Makefile:16-21]()

## 4. Code Quality and Linting

EnCodec uses static analysis tools to maintain code quality and consistency.

```mermaid
flowchart LR
    A["make linter"] --> B["flake8"]
    A --> C["mypy"]
    
    B --> D["Style Checks"]
    B --> E["Code Complexity"]
    B --> F["Error Detection"]
    
    C --> G["Type Checking"]
    C --> H["Interface Validation"]
```

### 4.1 Running Linters

To run the linters, use the `make linter` command, which executes:

- **flake8**: Enforces PEP 8 style guide, checks for logical errors, and enforces code complexity limits
- **mypy**: Performs static type checking to catch type-related errors early

These tools help maintain code quality and consistency across the codebase.

Sources: [Makefile:5-6](), [.github/workflows/linter.yml:21-23]()

## 5. Documentation

EnCodec uses pdoc3 to generate HTML documentation from docstrings and module structures.

```mermaid
flowchart TD
    A["Documentation"] --> B["Generate HTML<br>make docs"]
    A --> C["View Locally<br>make live"]
    
    B --> D["pdoc3 --html -o docs -f encodec"]
    C --> E["pdoc3 --http : encodec"]
    
    B --> F["Output: docs/ directory"]
    C --> G["HTTP Server<br>localhost"]
```

### 5.1 Generating Documentation

To generate documentation, use the `make docs` command, which runs pdoc3 to create HTML documentation in the `docs/` directory.

To view the documentation locally through a web server, use the `make live` command, which starts a local HTTP server.

Sources: [Makefile:23-24](), [Makefile:32-33]()

### 5.2 Documentation Deployment

The documentation is automatically built and deployed to GitHub Pages when changes are pushed to the main branch through a GitHub Actions workflow.

Sources: [.github/workflows/documentation.yml:1-33]()

## 6. Continuous Integration

EnCodec uses GitHub Actions for continuous integration, with three primary workflows:

```mermaid
flowchart TD
    A["GitHub Actions<br>Workflows"] --> B["Linter<br>linter.yml"]
    A --> C["Tests<br>tests.yml"]
    A --> D["Documentation<br>documentation.yml"]
    
    B --> E["Run on Push to main<br>and Pull Requests"]
    C --> E
    D --> F["Run on Push to main"]
    
    E --> G["Install Dependencies<br>pip install '.[dev]'"]
    F --> G
    
    G --> H["Execute Make Target"]
    
    H --> I["make linter"]
    H --> J["make tests"]
    H --> K["make docs"]
    
    K --> L["Deploy to gh-pages"]
```

The three workflows are:

1. **Linter Workflow**: Runs code quality checks on push to main and pull requests
2. **Tests Workflow**: Runs all tests on push to main and pull requests
3. **Documentation Workflow**: Builds and deploys documentation to GitHub Pages on push to main

These workflows ensure that code quality is maintained, tests pass, and documentation is kept up to date.

Sources: [.github/workflows/linter.yml:1-24](), [.github/workflows/tests.yml:1-24](), [.github/workflows/documentation.yml:1-33]()

## 7. Building Distribution Packages

To create a distribution package for EnCodec, use the `make dist` command, which:

1. Generates documentation (via the `docs` target)
2. Runs `python3 setup.py sdist` to create a source distribution

The resulting distribution package will be placed in the `dist/` directory.

To clean up build artifacts, use the `make clean` command, which removes the `docs/`, `dist/`, and `*.egg-info` directories.

Sources: [Makefile:26-30]()

## 8. End-to-End Build Process

```mermaid
flowchart TD
    A["make all"] --> B["make linter"]
    A --> C["make tests"]
    A --> D["make docs"]
    A --> E["make dist"]
    
    B --> F["flake8 encodec"]
    B --> G["mypy encodec"]
    
    C --> H["Module Tests"]
    C --> I["Integration Tests"]
    
    D --> J["pdoc3 --html -o docs -f encodec"]
    
    E --> D
    E --> K["python3 setup.py sdist"]
    
    H --> L["Run Python Modules<br>as Tests"]
    I --> M["Compression/<br>Decompression<br>Tests"]
```

The complete end-to-end build process can be executed using the `make all` command, which runs:

1. Linting checks for code quality
2. All tests to verify functionality
3. Documentation generation
4. Distribution package creation

This provides a convenient way to validate and build the entire project in one step.

Sources: [Makefile:3]()

---

# Page: Bug Reporting

# Bug Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides guidelines for reporting bugs in the EnCodec neural audio codec system. Proper bug reporting helps maintainers efficiently address issues in the codebase. For information about testing the codebase, see [Building and Testing](#5.2).

## Bug Reporting Workflow

The following diagram illustrates the recommended process for reporting bugs in the EnCodec repository:

```mermaid
flowchart TD
    A["Bug Discovered"] --> B{"Verify Bug"}
    B --> C{"Is it reproducible?"}
    C -->|"No"| D["Gather more information"]
    D --> B
    C -->|"Yes"| E{"Is it already reported?"}
    E -->|"Yes"| F["Comment on existing issue"]
    E -->|"No"| G["Create new issue using bug template"]
    G --> H["Issue is reviewed by maintainers"]
    H --> I["Additional information requested (if needed)"]
    I --> J["Issue resolution"]
    F --> J
```

Sources: [.github/ISSUE_TEMPLATE/bug.md:1-34](), [CONTRIBUTING.md:23-29]()

## Issue Templates

EnCodec provides dedicated GitHub issue templates for different types of reports:

```mermaid
graph TD
    A["GitHub Issues"] --> B["Bug Reports"]
    A --> C["Questions/Help/Support"]
    
    B --> D["For code not working as expected"]
    C --> E["For questions about paper/code/algorithm"]
    
    D --> F["Uses .github/ISSUE_TEMPLATE/bug.md"]
    E --> G["Uses .github/ISSUE_TEMPLATE/question.md"]
```

Sources: [.github/ISSUE_TEMPLATE/bug.md:1-34](), [.github/ISSUE_TEMPLATE/question.md:1-11]()

## Bug Report Template Guide

When filing a bug report, use the provided template structure to ensure all necessary information is included. The template is organized into specific sections to help maintainers understand and reproduce the issue:

| Section | Purpose | Content Guidelines |
|---------|---------|-------------------|
| Bug Description | Summarize the issue | Clear, concise explanation of what's not working |
| Steps to Reproduce | Enable reproduction | Numbered steps with exact commands/inputs |
| Expected Behavior | Clarify requirements | Description of what should happen when steps are followed |
| Actual Behavior | Detail the issue | What actually happens, including error messages or screenshots |
| Environment | Provide context | Python/PyTorch versions, OS, hardware specifications |

Sources: [.github/ISSUE_TEMPLATE/bug.md:7-33]()

## Required Information

When reporting issues with EnCodec, your environment details are particularly important due to potential dependencies on specific versions of PyTorch, torchaudio, and hardware capabilities. Always include:

```mermaid
graph TD
    A["Environment Information"] --> B["Python and PyTorch versions"]
    A --> C["Operating system and version"]
    A --> D["Hardware details"]
    D --> D1["GPU or CPU"]
    D --> D2["RAM amount"]
    D --> D3["CUDA version (if applicable)"]
    B --> B1["Particularly important for compatibility issues"]
    C --> C1["Helps identify platform-specific bugs"]
```

Sources: [.github/ISSUE_TEMPLATE/bug.md:28-33]()

## Example Bug Report Structure

Here is an annotated structure of an effective bug report for EnCodec:

```
## 🐛 Bug Report
EnCodec 48kHz model fails to process stereo audio longer than 10 seconds

## To Reproduce
1. Install encodec from main branch
2. Load a stereo 48kHz WAV file longer than 10 seconds
3. Run the following code:
   model = EncodecModel.encodec_model_48khz()
   with torch.no_grad():
       encoded_frames = model.encode(wav)

## Expected behavior
The model should process the audio and return encoded frames

## Actual Behavior
RuntimeError: CUDA out of memory. Tried to allocate 1.97 GiB.
(Full stack trace attached in comments)

## Your Environment
- Python 3.9.7 and PyTorch 1.11.0
- Operating system: Ubuntu 20.04
- Hardware: NVIDIA RTX 3080 GPU with 10GB VRAM
```

Sources: [.github/ISSUE_TEMPLATE/bug.md:7-33]()

## Security Vulnerability Reporting

For security-related bugs, a different process must be followed:

```mermaid
flowchart LR
    A["Security Bug Discovered"] --> B["DO NOT file public GitHub issue"]
    B --> C["Use Meta's Whitehat Program"]
    C --> D["https://www.facebook.com/whitehat/"]
```

Sources: [CONTRIBUTING.md:27-29]()

## Contributing Bug Fixes

If you're able to fix a bug you've found:

1. Fork the repository from the `main` branch
2. Create a new branch for your fix
3. Add tests that verify the fix
4. Ensure the test suite passes
5. Submit a pull request with a clear description of the fix

Note that while the EnCodec team welcomes bug fixes, they may not accept many feature addition PRs as EnCodec is primarily a research implementation.

Sources: [CONTRIBUTING.md:5-9](), [CONTRIBUTING.md:10-15]()

## Common Issues and Troubleshooting

When experiencing issues with EnCodec, consider these common scenarios:

1. **Memory errors**: The 48kHz model processes audio in 1-second chunks with 1% overlap but may require significant memory for long audio files
2. **Bandwidth selection issues**: Verify you're using a supported bandwidth (1.5, 3, 6, 12, or 24 kbps)
3. **Model loading errors**: Check compatibility between your PyTorch version and the pre-trained models

Before reporting, try the following troubleshooting steps:
- Update to the latest version of EnCodec
- Verify your PyTorch and torchaudio installations
- For GPU-related issues, confirm your CUDA installation is compatible

## Best Practices for Bug Reporting

For the most effective bug reports:

1. **Be specific and concise** in your descriptions
2. **Include minimal reproducible examples**
3. **One bug per report** - create separate issues for different problems
4. **Respond promptly** to requests for additional information
5. **Check existing issues** before creating a new one to avoid duplicates

Following these guidelines will help maintainers address issues more efficiently and improve the EnCodec system for all users.