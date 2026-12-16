<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 3 Quick Start · fetched 2026-11-18 -->

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/example_qwen3_asr_transformers.py](examples/example_qwen3_asr_transformers.py)
- [examples/example_qwen3_asr_vllm.py](examples/example_qwen3_asr_vllm.py)

</details>



This page provides minimal working examples to get you started with Qwen3-ASR for basic audio transcription. After following these examples, you will be able to transcribe audio files in 52 languages, process batches of audio, and optionally extract word-level timestamps.

**Prerequisites**: Before proceeding, ensure you have installed the `qwen-asr` package as described in [Installation](#2). For detailed API documentation, see [Core API](#4). For information about choosing between inference backends, see [Inference Backends](#5).

---

## Basic Workflow

Qwen3-ASR provides two initialization paths with identical `transcribe()` interfaces:

```mermaid
flowchart TD
    Install["Install Package<br/>pip install qwen-asr"]
    
    subgraph "Backend Selection"
        TF["Transformers Backend<br/>Qwen3ASRModel.from_pretrained()"]
        VL["vLLM Backend<br/>Qwen3ASRModel.LLM()"]
    end
    
    subgraph "Common Interface"
        Transcribe["model.transcribe(audio, language, return_time_stamps)"]
    end
    
    subgraph "Output"
        Result["List[ASRTranscription]<br/>.text: str<br/>.language: str<br/>.time_stamps: List[TimeStamp]"]
    end
    
    Install --> TF
    Install --> VL
    TF --> Transcribe
    VL --> Transcribe
    Transcribe --> Result
```

**Backend Comparison**:

| Backend | Initialization | Use Case | Streaming Support |
|---------|---------------|----------|-------------------|
| Transformers | `Qwen3ASRModel.from_pretrained()` | Quick testing, CPU inference | No |
| vLLM | `Qwen3ASRModel.LLM()` | Production, high throughput | Yes |

**Sources**: [README.md:97-206](), [README.md:208-243](), [qwen_asr/inference/qwen3_asr.py:122-200]()

---

## Transformers Backend: Quick Start

The Transformers backend uses `Qwen3ASRModel.from_pretrained()` and is suitable for quick testing and development.

```python
import torch
from qwen_asr import Qwen3ASRModel

# Initialize model
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    max_inference_batch_size=32,
    max_new_tokens=256,
)

# Transcribe audio
results = model.transcribe(
    audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav",
    language=None,  # Auto-detect language
)

# Access results
print(results[0].language)  # "English"
print(results[0].text)      # Transcribed text
```

**Class and Method Mapping**:

```mermaid
classDiagram
    class Qwen3ASRModel {
        +from_pretrained(model, dtype, device_map, ...) Qwen3ASRModel$
        +transcribe(audio, language, return_time_stamps) List[ASRTranscription]
    }
    
    class ASRTranscription {
        +str text
        +str language
        +List~TimeStamp~ time_stamps
    }
    
    Qwen3ASRModel --> ASRTranscription : returns
```

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str` | Model ID: `"Qwen/Qwen3-ASR-1.7B"` or `"Qwen/Qwen3-ASR-0.6B"` |
| `dtype` | `torch.dtype` | `torch.bfloat16` recommended for GPU |
| `device_map` | `str` | Device placement: `"cuda:0"`, `"cpu"`, or `"auto"` |
| `max_inference_batch_size` | `int` | Batch limit to prevent OOM (default: 32, -1 for unlimited) |
| `max_new_tokens` | `int` | Max generation length (increase for long audio) |

**Sources**: [README.md:146-170](), [examples/example_qwen3_asr_transformers.py:128-141](), [qwen_asr/inference/qwen3_asr.py:122-157]()

---

## vLLM Backend: Quick Start

The vLLM backend uses `Qwen3ASRModel.LLM()` and provides high-throughput inference with streaming support.

**Installation**: Requires vLLM extra: `pip install qwen-asr[vllm]`

```python
import torch
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    # Initialize model
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",
        gpu_memory_utilization=0.7,
        max_inference_batch_size=128,
        max_new_tokens=4096,
    )

    # Transcribe audio
    results = model.transcribe(
        audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav",
        language=None,
    )

    # Access results
    print(results[0].language)  # "English"
    print(results[0].text)      # Transcribed text
```

**Important**: Code must be wrapped in `if __name__ == '__main__':` to avoid multiprocessing errors (see [vLLM Troubleshooting](https://docs.vllm.ai/en/latest/usage/troubleshooting/#python-multiprocessing)).

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str` | Model ID: `"Qwen/Qwen3-ASR-1.7B"` or `"Qwen/Qwen3-ASR-0.6B"` |
| `gpu_memory_utilization` | `float` | GPU memory fraction to use (0.0-1.0, default: 0.9) |
| `max_inference_batch_size` | `int` | Batch limit (default: -1 unlimited) |
| `max_new_tokens` | `int` | Max generation length |

**Performance**: The 0.6B model achieves 2000× throughput at concurrency 128 with vLLM.

**Sources**: [README.md:208-243](), [examples/example_qwen3_asr_vllm.py:131-148](), [qwen_asr/inference/qwen3_asr.py:159-200]()

---

## Audio Input Formats

Both backends accept audio in four formats via the `transcribe()` method:

```mermaid
flowchart TD
    subgraph "Input Types"
        URL["str: URL<br/>https://example.com/audio.wav"]
        Path["str: File Path<br/>/path/to/audio.wav"]
        Base64["str: Data URL<br/>data:audio/wav;base64,...]
        Array["Tuple[np.ndarray, int]<br/>(waveform, sample_rate)"]
    end
    
    subgraph "Processing"
        Norm["normalize_audios()<br/>Convert to 16kHz mono float32"]
    end
    
    subgraph "transcribe() Method"
        Single["Single Input<br/>audio=input"]
        Batch["Batch Input<br/>audio=[input1, input2, ...]"]
    end
    
    URL --> Norm
    Path --> Norm
    Base64 --> Norm
    Array --> Norm
    
    Norm --> Single
    Norm --> Batch
```

### Example: All Input Formats

```python
import numpy as np

# URL input
results = model.transcribe(
    audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav"
)

# Local file path
results = model.transcribe(audio="/path/to/audio.wav")

# NumPy array (float32, 16kHz recommended)
audio_array = np.random.randn(16000).astype(np.float32)
results = model.transcribe(audio=(audio_array, 16000))

# Base64 data URL
results = model.transcribe(
    audio="data:audio/wav;base64,UklGRiQAAABXQVZF..."
)
```

**Audio Preprocessing**: All inputs are automatically normalized to 16kHz mono float32 format by `normalize_audios()` in [qwen_asr/inference/qwen3_asr.py:228]().

**Sources**: [README.md:148-149](), [examples/example_qwen3_asr_transformers.py:84-98](), [qwen_asr/inference/qwen3_asr.py:228]()

---

## Batch Processing

Process multiple audio files in a single `transcribe()` call by passing lists:

```python
results = model.transcribe(
    audio=[
        "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_zh.wav",
        "https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav",
        "/local/path/audio.wav",
    ],
    language=["Chinese", "English", None],  # Per-sample language forcing
    context=["", "交易 停滞", ""],  # Per-sample context hints
)

for i, result in enumerate(results):
    print(f"Audio {i}: [{result.language}] {result.text}")
```

### Batch Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio` | `Union[AudioInput, List[AudioInput]]` | Single audio or list of mixed-format inputs |
| `language` | `Union[str, List[str], None]` | Language per sample or `None` for auto-detect |
| `context` | `Union[str, List[str]]` | Optional context/vocabulary hints per sample |
| `return_time_stamps` | `bool` | Enable timestamp generation (requires forced aligner) |

**Initialization Limits**:
- `max_inference_batch_size`: Batch size limit to prevent OOM (set during `from_pretrained()` or `LLM()`)
- vLLM backend supports higher concurrency (128+) than Transformers backend (typically 8-32)

**Sources**: [README.md:193-204](), [examples/example_qwen3_asr_transformers.py:84-98](), [examples/example_qwen3_asr_vllm.py:88-102]()

---

## Generating Timestamps

Enable word-level or character-level timestamps by initializing with `Qwen3ForcedAligner-0.6B`:

### Transformers Backend with Timestamps

```python
import torch
from qwen_asr import Qwen3ASRModel

model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    dtype=torch.bfloat16,
    device_map="cuda:0",
    max_inference_batch_size=32,
    max_new_tokens=256,
    forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
    forced_aligner_kwargs=dict(
        dtype=torch.bfloat16,
        device_map="cuda:0",
        # attn_implementation="flash_attention_2",  # Recommended
    ),
)

results = model.transcribe(
    audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_zh.wav",
    language="Chinese",
    return_time_stamps=True,
)

# Access timestamps
for segment in results[0].time_stamps:
    print(f"{segment.text}: {segment.start_time:.2f}s - {segment.end_time:.2f}s")
```

### vLLM Backend with Timestamps

```python
import torch
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",
        gpu_memory_utilization=0.7,
        forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",
        forced_aligner_kwargs=dict(
            dtype=torch.bfloat16,
            device_map="cuda:0",
        ),
    )

    results = model.transcribe(
        audio="https://qianwen-res.oss-cn-beijing.aliyuncs.com/Qwen3-ASR-Repo/asr_en.wav",
        return_time_stamps=True,
    )
```

### Output Data Structure

```mermaid
classDiagram
    class ASRTranscription {
        +str text
        +str language
        +Optional~List[TimeStamp]~ time_stamps
    }
    
    class TimeStamp {
        +str text
        +float start_time
        +float end_time
    }
    
    ASRTranscription "1" --> "*" TimeStamp : contains when return_time_stamps=True
```

**Supported Languages**: Chinese, English, Cantonese, French, German, Italian, Japanese, Korean, Portuguese, Russian, Spanish (11 languages)

**Performance Note**: Install FlashAttention 2 (`pip install flash-attn --no-build-isolation`) to accelerate forced aligner inference.

**Sources**: [README.md:172-204](), [README.md:289-314](), [examples/example_qwen3_asr_transformers.py:101-124](), [examples/example_qwen3_asr_vllm.py:105-128]()

---

## Model Selection

Qwen3-ASR provides two model sizes:

| Model | Parameters | Use Case | Throughput | Accuracy |
|-------|-----------|----------|------------|----------|
| `Qwen/Qwen3-ASR-1.7B` | 1.7B | Best accuracy for production | Standard | Highest |
| `Qwen/Qwen3-ASR-0.6B` | 0.6B | High-throughput scenarios | 2000× at batch 128 (vLLM) | High |

Both models support the same 52 languages and 22 Chinese dialects.

**Sources**: [README.md:55-59](), [README.md:76-79]()

---

## Initialization Parameter Reference

### Transformers Backend Parameters

```mermaid
graph TD
    subgraph "Qwen3ASRModel.from_pretrained()"
        Required["model: str<br/>dtype: torch.dtype<br/>device_map: str"]
        
        Generation["max_inference_batch_size: int = 32<br/>max_new_tokens: int = 256"]
        
        Optional["attn_implementation: str = 'eager'<br/>forced_aligner: str = None<br/>forced_aligner_kwargs: dict = {}"]
    end
```

**Common Configuration**:

```python
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",                          # or "Qwen/Qwen3-ASR-0.6B"
    dtype=torch.bfloat16,                           # torch.float16 or torch.bfloat16
    device_map="cuda:0",                            # "cuda:0", "cpu", or "auto"
    max_inference_batch_size=32,                   # -1 for unlimited
    max_new_tokens=256,                             # 1024+ for long audio
    attn_implementation="flash_attention_2",       # Requires flash-attn package
)
```

### vLLM Backend Parameters

```mermaid
graph TD
    subgraph "Qwen3ASRModel.LLM()"
        Required2["model: str"]
        
        GPU["gpu_memory_utilization: float = 0.9<br/>tensor_parallel_size: int = 1"]
        
        Generation2["max_inference_batch_size: int = -1<br/>max_new_tokens: int = 4096"]
        
        Optional2["forced_aligner: str = None<br/>forced_aligner_kwargs: dict = {}"]
    end
```

**Common Configuration**:

```python
if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",               # or "Qwen/Qwen3-ASR-0.6B"
        gpu_memory_utilization=0.7,                # 0.0-1.0, default 0.9
        max_inference_batch_size=128,              # -1 for unlimited
        max_new_tokens=4096,                       # Higher limit for vLLM
    )
```

### Parameter Comparison

| Parameter | Transformers | vLLM | Description |
|-----------|--------------|------|-------------|
| `model` | Required | Required | Model ID or local path |
| `dtype` | `torch.bfloat16` | N/A | Data type (vLLM auto-selects) |
| `device_map` | `"cuda:0"` | N/A | Device placement (vLLM auto-manages) |
| `gpu_memory_utilization` | N/A | `0.9` | GPU memory fraction |
| `max_new_tokens` | `256` | `4096` | Generation length limit |
| `attn_implementation` | `"eager"` | N/A | Attention backend |

**Long Audio**: Increase `max_new_tokens` for audio >30 seconds to prevent truncation.

**Sources**: [README.md:154-161](), [README.md:217-228](), [qwen_asr/inference/qwen3_asr.py:122-200]()

---

## Next Steps

After completing this quick start, explore these topics:

| Topic | Page | Purpose |
|-------|------|---------|
| vLLM Backend | [Inference Backends](#5) | High-throughput inference (2000× faster for 0.6B model) |
| Streaming Inference | [Streaming Inference](#5.3) | Real-time transcription with configurable chunk sizes |
| Web UI Demo | [CLI Tools](#6) | Interactive Gradio or Flask demos |
| Language Control | [Language Detection and Forcing](#7.2) | Force specific output languages or dialects |
| Batch Optimization | [Batch Processing](#7.1) | Advanced batching strategies |
| Fine-tuning | [Fine-tuning](#8) | Adapt models to custom domains or languages |
| Production Deployment | [Deployment](#9) | Docker, DashScope API, and scaling considerations |

**Sources**: [README.md:29-44]()

---

## Code Entity Reference

The following table maps common quick start operations to their code entities:

| Operation | Class/Method | Module |
|-----------|--------------|--------|
| Initialize model | `Qwen3ASRModel.from_pretrained()` | `qwen_asr.Qwen3ASRModel` |
| Transcribe audio | `model.transcribe()` | `qwen_asr.Qwen3ASRModel.transcribe` |
| Parse API output | `parse_asr_output()` | `qwen_asr.parse_asr_output` |
| Initialize aligner | `Qwen3ForcedAligner.from_pretrained()` | `qwen_asr.Qwen3ForcedAligner` |
| Align audio/text | `aligner.align()` | `qwen_asr.Qwen3ForcedAligner.align` |

For complete API documentation, see [Core API](#4).

**Sources**: [qwen_asr/__init__.py:20-23](), [README.md:148-314]()

---

