<!-- source: DeepWiki mcp.deepwiki.com · repo hubertsiuzdak/snac · page 3 API Reference · fetched 2026-12-09 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [snac/__init__.py](snac/__init__.py)
- [snac/snac.py](snac/snac.py)

</details>



This page provides a comprehensive reference for the SNAC (Multi-Scale Neural Audio Codec) API. It documents all public classes, methods, and parameters available to users of the library. For a general overview of SNAC, see [Overview](#1). For details on the internal components, see [Core Components](#2).

## SNAC Class

The `SNAC` class is the primary interface for encoding and decoding audio using the Multi-Scale Neural Audio Codec. It encapsulates the encoder, vector quantizer, and decoder components.

```mermaid
classDiagram
    class SNAC {
        +int sampling_rate
        +int encoder_dim
        +list encoder_rates
        +int decoder_dim
        +list decoder_rates
        +int latent_dim
        +int hop_length
        +int n_codebooks
        +int codebook_size
        +int codebook_dim
        +list vq_strides
        +int attn_window_size
        +Encoder encoder
        +ResidualVectorQuantize quantizer
        +Decoder decoder
        +forward(audio_data) Tensor, List[Tensor]
        +encode(audio_data) List[Tensor]
        +decode(codes) Tensor
        +preprocess(audio_data) Tensor
        +from_config(config_path)$ SNAC
        +from_pretrained(repo_id)$ SNAC
    }
```

Sources: [snac/snac.py:14-114]()

### Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sampling_rate` | int | 44100 | Audio sampling rate in Hz |
| `encoder_dim` | int | 64 | Base dimension for encoder |
| `encoder_rates` | List[int] | [3, 3, 7, 7] | Downsampling rates for each encoder layer |
| `latent_dim` | int | None | Dimension of latent representation (defaults to `encoder_dim * (2 ** len(encoder_rates))`) |
| `decoder_dim` | int | 1536 | Base dimension for decoder |
| `decoder_rates` | List[int] | [7, 7, 3, 3] | Upsampling rates for each decoder layer |
| `attn_window_size` | int | 32 | Window size for local attention |
| `codebook_size` | int | 4096 | Number of vectors in each codebook |
| `codebook_dim` | int | 8 | Dimension of each codebook vector |
| `vq_strides` | List[int] | [8, 4, 2, 1] | Strides defining the temporal resolution of each residual codebook |
| `noise` | bool | True | Whether to add noise during decoding |
| `depthwise` | bool | True | Whether to use depthwise separable convolutions |

Sources: [snac/snac.py:15-29]()

### Methods

#### encode

```python
def encode(self, audio_data: torch.Tensor) -> List[torch.Tensor]:
```

Encodes audio data into discrete codes.

**Parameters:**
- `audio_data` (torch.Tensor): Audio tensor with shape `(batch_size, 1, time)`

**Returns:**
- List[torch.Tensor]: A list of token sequences, each with different temporal resolution

Sources: [snac/snac.py:82-86]()

#### decode

```python
def decode(self, codes: List[torch.Tensor]) -> torch.Tensor:
```

Decodes discrete codes back into audio.

**Parameters:**
- `codes` (List[torch.Tensor]): List of token sequences returned by `encode`

**Returns:**
- torch.Tensor: Reconstructed audio with shape `(batch_size, 1, time)`

Sources: [snac/snac.py:88-91]()

#### forward

```python
def forward(self, audio_data: torch.Tensor) -> Tuple[torch.Tensor, List[torch.Tensor]]:
```

Encodes and then decodes audio in a single call.

**Parameters:**
- `audio_data` (torch.Tensor): Audio tensor with shape `(batch_size, 1, time)`

**Returns:**
- Tuple[torch.Tensor, List[torch.Tensor]]: 
  - Reconstructed audio with shape `(batch_size, 1, time)`
  - List of token sequences (codes) as returned by `encode`

Sources: [snac/snac.py:74-80]()

#### preprocess

```python
def preprocess(self, audio_data):
```

Preprocesses audio data by padding it to ensure it's compatible with the model architecture.

**Parameters:**
- `audio_data` (torch.Tensor): Audio tensor

**Returns:**
- torch.Tensor: Padded audio tensor

Sources: [snac/snac.py:66-72]()

#### from_pretrained

```python
@classmethod
def from_pretrained(cls, repo_id, **kwargs):
```

Loads a pretrained SNAC model from Hugging Face Hub or a local directory.

**Parameters:**
- `repo_id` (str): Hugging Face model repository ID or local directory path
- `**kwargs`: Additional arguments passed to `hf_hub_download`

**Returns:**
- SNAC: Initialized SNAC model with loaded weights

Sources: [snac/snac.py:100-114]()

#### from_config

```python
@classmethod
def from_config(cls, config_path):
```

Initializes a SNAC model from a configuration file.

**Parameters:**
- `config_path` (str): Path to the JSON configuration file

**Returns:**
- SNAC: Initialized SNAC model

Sources: [snac/snac.py:93-98]()

## API Usage Flow

The following diagram illustrates the typical flow of using the SNAC API:

```mermaid
flowchart TD
    subgraph "Model Initialization"
        A["Import SNAC"] --> B["SNAC.from_pretrained()"]
        B --> C["Initialized model"]
    end
    
    subgraph "Audio Processing"
        D["Input audio\n(tensor)"] --> E["model.encode(audio)"]
        E --> F["discrete codes\n(List[Tensor])"]
        F --> G["model.decode(codes)"]
        G --> H["reconstructed audio\n(tensor)"]
    end
    
    subgraph "Alternative Flow"
        D --> I["model(audio)"]
        I --> J["reconstructed audio\nand codes"]
    end
    
    C --> E
    C --> I
```

Sources: [README.md:33-68](), [snac/snac.py:74-91]()

## Data Structures

### Input and Output Formats

```mermaid
classDiagram
    class AudioInput {
        shape: [batch_size, 1, time_samples]
        type: torch.Tensor
        channels: 1 (mono)
    }
    
    class Codes {
        type: List[torch.Tensor]
        elements: Multiple tensors of shape [batch_size, codebook_dim, time_steps]
        variable_lengths: Each code has different temporal resolution
    }
    
    class AudioOutput {
        shape: [batch_size, 1, time_samples]
        type: torch.Tensor
        channels: 1 (mono)
    }
    
    AudioInput --> Codes : encode()
    Codes --> AudioOutput : decode()
```

Sources: [snac/snac.py:74-91](), [README.md:61-68]()

## Pretrained Models

SNAC provides several pretrained models accessible through the `from_pretrained` method:

| Model ID | Bitrate | Sample Rate | Parameters | Recommended Use Case |
|----------|---------|-------------|------------|----------------------|
| `hubertsiuzdak/snac_24khz` | 0.98 kbps | 24 kHz | 19.8 M | Speech |
| `hubertsiuzdak/snac_32khz` | 1.9 kbps | 32 kHz | 54.5 M | Music / Sound Effects |
| `hubertsiuzdak/snac_44khz` | 2.6 kbps | 44 kHz | 54.5 M | Music / Sound Effects |

Sources: [README.md:23-31]()

## Example Usage

Here's a basic example of using the SNAC API:

```python
import torch
from snac import SNAC

# Load a pretrained model
model = SNAC.from_pretrained("hubertsiuzdak/snac_32khz").eval().cuda()

# Create or load your audio (shape: batch_size, channels, time)
audio = torch.randn(1, 1, 32000).cuda()  # Example with 1 second of audio at 32kHz

# Encode audio to discrete codes
with torch.inference_mode():
    codes = model.encode(audio)
    
    # Decode codes back to audio
    audio_hat = model.decode(codes)
    
    # Or use the combined encode-decode in one step
    audio_hat_2, codes_2 = model(audio)
```

Sources: [README.md:41-60]()

## Code Structure

The following diagram shows how the SNAC API is structured within the codebase:

```mermaid
graph TD
    subgraph "Public API"
        SnacInit["snac/__init__.py\nExports SNAC class"]
        SnacClass["snac/snac.py\nSNAC class implementation"]
    end
    
    subgraph "Internal Components"
        EncoderDecoder["snac/layers.py\nEncoder and Decoder"]
        VQ["snac/vq.py\nResidualVectorQuantize"]
        Attention["snac/attention.py\nLocalMHA"]
    end
    
    SnacInit --> SnacClass
    SnacClass --> EncoderDecoder
    SnacClass --> VQ
    EncoderDecoder --> Attention
```

Sources: [snac/__init__.py:1-4](), [snac/snac.py:10-12]()

## Notes and Limitations

- All pretrained models currently support only single-channel (mono) audio.
- The output of `encode()` is a list of token sequences with variable lengths, where each corresponds to a different temporal resolution.
- When using `forward()` or `encode()` followed by `decode()`, the audio is slightly padded internally to ensure compatibility with the model architecture.
- The `codes` structure reflects the multi-scale nature of SNAC, with different temporal resolutions for each level of the hierarchy.

Sources: [README.md:25-68](), [snac/snac.py:66-91]()

---

