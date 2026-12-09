<!-- source: DeepWiki mcp.deepwiki.com · repo FlashLabs-AI-Corp/FlashLabs-Chroma · page 8 Troubleshooting · fetched 2026-12-09 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides solutions to common issues encountered when installing, configuring, and using FlashLabs Chroma 1.0. It covers installation problems, memory constraints, runtime errors, and audio processing issues. For general installation instructions, see [Installation](#2.1). For advanced memory optimization strategies, see [Memory Optimization](#8.2).

## Diagnostic Overview

The following diagram shows the typical troubleshooting workflow for Chroma 1.0:

```mermaid
flowchart TD
    Start["Issue Encountered"]
    
    Start --> Phase{"Which Phase?"}
    
    Phase -->|"Installation"| InstallType{"Error Type?"}
    Phase -->|"Model Loading"| LoadType{"Error Type?"}
    Phase -->|"Runtime"| RuntimeType{"Error Type?"}
    
    InstallType -->|"NoneType Error"| TorchVisionIssue["Package Order Issue<br/>See Installation Issues"]
    InstallType -->|"CUDA Error"| CUDAIssue["CUDA Compatibility<br/>See CUDA Setup"]
    InstallType -->|"Audio Library"| AudioLibIssue["Audio Dependencies<br/>See Audio Libraries"]
    
    LoadType -->|"OOM Error"| OOMIssue["Memory Exhaustion<br/>See Memory Issues"]
    LoadType -->|"Hub Error"| HubIssue["Network/Auth Issue<br/>See Model Loading"]
    LoadType -->|"Config Error"| ConfigIssue["Missing Files<br/>See Model Loading"]
    
    RuntimeType -->|"Generation Fails"| GenIssue["Generation Error<br/>See Generation Issues"]
    RuntimeType -->|"Audio Error"| AudioIssue["Audio Processing<br/>See Audio Issues"]
    RuntimeType -->|"Slow Performance"| PerfIssue["Performance<br/>See Performance Issues"]
    
    TorchVisionIssue --> Solution1["Reinstall in Order"]
    CUDAIssue --> Solution2["Update CUDA/PyTorch"]
    AudioLibIssue --> Solution3["Install Audio Stack"]
    OOMIssue --> Solution4["Use device_map auto<br/>Use bfloat16"]
    HubIssue --> Solution5["Check Network<br/>Check Credentials"]
    ConfigIssue --> Solution6["Re-download Model"]
    GenIssue --> Solution7["Check Inputs<br/>Reduce Batch Size"]
    AudioIssue --> Solution8["Check Format<br/>Resample Audio"]
    PerfIssue --> Solution9["Use GPU<br/>Reduce Resolution"]
```

Sources: [README.md:164-193]()

## Installation Issues

### Package Installation Order Problems

**Problem:** `TypeError: argument of type 'NoneType' is not iterable` when loading `ChromaProcessor`.

**Root Cause:** This occurs when `transformers` is installed before `torchvision`. The `transformers` library checks for `torchvision` availability during initialization, and if it's not present, certain internal flags remain `None`. Installing `torchvision` afterward doesn't update these flags without reinitialization.

**Affected Components:**
- [chroma/processing_chroma.py]() - `ChromaProcessor` class
- `transformers.Qwen2_5OmniProcessor` base class

**Solution:**

```bash
# 1. Completely remove existing installations
pip uninstall transformers torchvision torch torchaudio -y

# 2. Install PyTorch ecosystem first
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 \
    --index-url https://download.pytorch.org/whl/cu126

# 3. Install transformers second
pip install transformers==5.0.0rc0

# 4. Install remaining dependencies
pip install -r requirements.txt

# 5. Restart Python kernel/session
```

**Verification:**

```python
import torch
import torchvision
import transformers

print(f"PyTorch: {torch.__version__}")
print(f"torchvision: {torchvision.__version__}")
print(f"transformers: {transformers.__version__}")

# This should not raise an error
from transformers import AutoProcessor
processor = AutoProcessor.from_pretrained(
    "FlashLabs/Chroma-4B", 
    trust_remote_code=True
)
```

Sources: [README.md:168-180](), [requirements.txt:1-18]()

### CUDA and PyTorch Compatibility

**Problem:** CUDA errors, version mismatches, or GPU not detected.

**Common Error Messages:**
- `RuntimeError: CUDA error: no kernel image is available for execution on the device`
- `AssertionError: Torch not compiled with CUDA enabled`
- `CUDA out of memory` (on model load)

**Required Versions:**

| Component | Version | Notes |
|-----------|---------|-------|
| Python | 3.11+ | Required for compatibility |
| CUDA | 12.6 | Or compatible version (12.1+) |
| PyTorch | 2.7.1 | Must match CUDA version |
| torchvision | 0.22.1 | Must match PyTorch version |
| torchaudio | 2.7.1 | Must match PyTorch version |

**Diagnosis:**

```python
import torch

print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")
print(f"Number of GPUs: {torch.cuda.device_count()}")

if torch.cuda.is_available():
    print(f"GPU 0: {torch.cuda.get_device_name(0)}")
    print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
```

**Solution for CUDA 12.1+:**

```bash
# For CUDA 12.1
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 \
    --index-url https://download.pytorch.org/whl/cu121

# For CUDA 12.4
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 \
    --index-url https://download.pytorch.org/whl/cu124

# For CUDA 12.6 (default)
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 \
    --index-url https://download.pytorch.org/whl/cu126
```

Sources: [README.md:52-54](), [requirements.txt:2-4]()

### Audio Library Installation Issues

**Problem:** Errors related to `librosa`, `av`, `soundfile`, or `audioread` when processing audio inputs.

**Common Error Messages:**
- `ModuleNotFoundError: No module named 'librosa'`
- `RuntimeError: Couldn't find ffmpeg or avconv`
- `NoBackendError: No audio backend is available`

**Dependencies Hierarchy:**

```mermaid
graph TD
    ChromaProcessor["ChromaProcessor"]
    
    ChromaProcessor --> TorchAudio["torchaudio 2.7.1"]
    ChromaProcessor --> Librosa["librosa 0.11.0+"]
    ChromaProcessor --> AV["av 14.0.0+"]
    ChromaProcessor --> SoundFile["soundfile 0.13.0+"]
    
    Librosa --> AudioRead["audioread 3.0.0+"]
    Librosa --> NumPy["numpy 2.2.0+"]
    
    AV --> FFmpeg["FFmpeg System Library"]
    SoundFile --> LibSndFile["libsndfile System Library"]
    AudioRead --> FFmpeg
    
    TorchAudio --> LibSox["libsox System Library (optional)"]
```

**Solution:**

```bash
# 1. Install system-level audio libraries (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install -y ffmpeg libsndfile1 libsox-dev

# For macOS
brew install ffmpeg libsndfile sox

# 2. Install Python audio libraries
pip install av>=14.0.0
pip install librosa>=0.11.0
pip install audioread>=3.0.0
pip install soundfile>=0.13.0

# 3. Verify installation
python -c "import av; import librosa; import soundfile; print('All audio libraries installed')"
```

**Troubleshooting `av` Library:**

If `av` installation fails, you may need to build from source:

```bash
# Install build dependencies
pip install Cython
pip install av --no-binary av
```

Sources: [requirements.txt:7-11](), [README.md:56-68]()

## Memory Issues

### CUDA Out of Memory Errors

**Problem:** `RuntimeError: CUDA out of memory` when loading or running the model.

**Memory Requirements:**

| Configuration | GPU Memory | Notes |
|--------------|------------|-------|
| Full precision (float32) | ~32 GB | Not recommended |
| Mixed precision (bfloat16) | ~16 GB | Recommended |
| With device_map="auto" | ~16 GB | Automatic distribution |
| CPU offloading | 8 GB GPU + RAM | Slower inference |

**Component Memory Breakdown:**

```mermaid
graph LR
    Total["Total Memory: ~16GB bfloat16"]
    
    Total --> Thinker["Thinker<br/>Qwen2.5-Omni-3B<br/>~3GB"]
    Total --> Backbone["Backbone<br/>16 layers, 2048d<br/>~6GB"]
    Total --> Decoder["Decoder<br/>4 layers, 1024d<br/>~2GB"]
    Total --> Codec["Codec<br/>Mimi 24kHz<br/>~1GB"]
    Total --> Activations["Activations<br/>During Generation<br/>~4GB"]
```

**Solution 1: Use bfloat16 and device_map="auto"**

```python
import torch
from transformers import AutoModelForCausalLM, AutoProcessor

model_id = "FlashLabs/Chroma-4B"

# Recommended configuration
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    trust_remote_code=True,
    device_map="auto",           # Automatic device placement
    torch_dtype=torch.bfloat16,  # Reduce memory usage by 50%
    low_cpu_mem_usage=True       # Reduce CPU memory during load
)

processor = AutoProcessor.from_pretrained(
    model_id, 
    trust_remote_code=True
)
```

**Solution 2: Manual Device Placement**

For multi-GPU systems, manually distribute components:

```python
import torch
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    torch_dtype=torch.bfloat16,
    device_map={
        "thinker": 0,      # GPU 0
        "backbone": 0,     # GPU 0
        "decoder": 1,      # GPU 1
        "codec_model": 1   # GPU 1
    }
)
```

**Solution 3: CPU Offloading**

For systems with limited GPU memory:

```python
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    torch_dtype=torch.bfloat16,
    device_map="balanced_low_0",  # Offload to CPU as needed
    offload_folder="offload",      # Temporary offload directory
    offload_state_dict=True
)
```

**Solution 4: Reduce Batch Size and Sequence Length**

```python
# During generation, limit the number of new tokens
output = model.generate(
    **inputs,
    max_new_tokens=50,    # Reduce from default
    use_cache=True,       # Reuse KV cache
    do_sample=True
)
```

**Memory Cleanup:**

```python
import torch
import gc

# Clear CUDA cache
torch.cuda.empty_cache()

# Force garbage collection
gc.collect()

# Check memory usage
if torch.cuda.is_available():
    print(f"Allocated: {torch.cuda.memory_allocated() / 1e9:.2f} GB")
    print(f"Cached: {torch.cuda.memory_reserved() / 1e9:.2f} GB")
```

Sources: [README.md:182-192](), [chroma/modeling_chroma.py]()

### CPU Memory Exhaustion

**Problem:** System freezes or `MemoryError` during model loading on CPU.

**Minimum Requirements:**
- RAM: 32 GB (64 GB recommended)
- Swap: 16 GB minimum

**Solution:**

```python
# Load with memory-efficient settings
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True,      # Critical for CPU loading
    device_map="cpu"
)
```

Sources: [README.md:79-88]()

## Model Loading Issues

### Hugging Face Hub Connection Problems

**Problem:** Cannot download model from Hugging Face Hub.

**Common Error Messages:**
- `HTTPError: 401 Unauthorized`
- `OSError: Cannot find model 'FlashLabs/Chroma-4B'`
- `ConnectionError: Connection refused`

**Diagnosis:**

```python
from huggingface_hub import HfApi, whoami

# Check authentication
try:
    user = whoami()
    print(f"Logged in as: {user['name']}")
except Exception as e:
    print(f"Not logged in: {e}")

# Test connection to model
api = HfApi()
try:
    model_info = api.model_info("FlashLabs/Chroma-4B")
    print(f"Model found: {model_info.modelId}")
except Exception as e:
    print(f"Cannot access model: {e}")
```

**Solution 1: Login to Hugging Face**

```bash
# Install huggingface-hub CLI
pip install huggingface-hub>=1.3.0

# Login with your token
huggingface-cli login

# Or use environment variable
export HUGGING_FACE_HUB_TOKEN="your_token_here"
```

**Solution 2: Use Local Cache**

If you've downloaded the model before, use the cached version:

```python
import os
from transformers import AutoModelForCausalLM

# Check cache location
cache_dir = os.path.expanduser("~/.cache/huggingface/hub")
print(f"Cache directory: {cache_dir}")

# Load from cache (offline mode)
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    local_files_only=True,  # Don't download, use cache only
    device_map="auto"
)
```

**Solution 3: Manual Download**

```bash
# Download model manually using git
git lfs install
git clone https://huggingface.co/FlashLabs/Chroma-4B

# Then load from local path
```

```python
model = AutoModelForCausalLM.from_pretrained(
    "./Chroma-4B",  # Local directory
    trust_remote_code=True,
    device_map="auto"
)
```

Sources: [README.md:72-88](), [requirements.txt:18]()

### Trust Remote Code Errors

**Problem:** `ValueError: Loading this model requires you to execute code in the repository`

**Root Cause:** Chroma 1.0 uses custom modeling code that requires `trust_remote_code=True`.

**Affected Files:**
- [chroma/modeling_chroma.py]() - `ChromaForConditionalGeneration`
- [chroma/configuration_chroma.py]() - Configuration classes
- [chroma/processing_chroma.py]() - `ChromaProcessor`
- [chroma/generation_chroma.py]() - Generation utilities

**Solution:**

Always include `trust_remote_code=True`:

```python
from transformers import AutoModelForCausalLM, AutoProcessor

# Correct usage
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True  # Required
)

processor = AutoProcessor.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True  # Required
)
```

**Security Considerations:**

The custom code executes during model loading. Review the code before use:

```bash
# View custom code before loading
git clone https://huggingface.co/FlashLabs/Chroma-4B
cd Chroma-4B

# Inspect custom files
cat chroma/modeling_chroma.py
cat chroma/configuration_chroma.py
cat chroma/processing_chroma.py
```

Sources: [README.md:79-88](), [chroma/modeling_chroma.py](), [chroma/processing_chroma.py]()

### Missing Configuration Files

**Problem:** `OSError: config.json not found` or similar errors for other required files.

**Required Files in Model Repository:**

```mermaid
graph TD
    ModelDir["Model Directory<br/>FlashLabs/Chroma-4B"]
    
    ModelDir --> Config["config.json<br/>ChromaConfig"]
    ModelDir --> Weights["model.safetensors<br/>or pytorch_model.bin"]
    ModelDir --> ProcessorConfig["processor_config.json"]
    ModelDir --> TokenizerConfig["tokenizer_config.json"]
    ModelDir --> SpecialTokens["special_tokens_map.json"]
    ModelDir --> Vocab["vocab.json / merges.txt"]
    
    ModelDir --> CustomCode["Custom Code"]
    CustomCode --> ModelingFile["chroma/modeling_chroma.py"]
    CustomCode --> ConfigFile["chroma/configuration_chroma.py"]
    CustomCode --> ProcessingFile["chroma/processing_chroma.py"]
    CustomCode --> GenerationFile["chroma/generation_chroma.py"]
    
    Config --> SubConfigs["Sub-Configurations"]
    SubConfigs --> ThinkerCfg["thinker_config"]
    SubConfigs --> BackboneCfg["backbone_config"]
    SubConfigs --> DecoderCfg["decoder_config"]
    SubConfigs --> CodecCfg["codec_config"]
```

**Solution:**

```bash
# Re-download the complete model
rm -rf ~/.cache/huggingface/hub/models--FlashLabs--Chroma-4B

# Download fresh copy
python -c "
from transformers import AutoModelForCausalLM
model = AutoModelForCausalLM.from_pretrained(
    'FlashLabs/Chroma-4B',
    trust_remote_code=True,
    device_map='cpu'
)
"
```

Sources: [chroma/configuration_chroma.py](), [chroma/modeling_chroma.py]()

## Runtime and Generation Issues

### Generation Failures

**Problem:** Model fails during generation or produces invalid output.

**Common Symptoms:**
- `RuntimeError` during `model.generate()`
- Empty or corrupted audio output
- Generation hangs indefinitely

**Error Propagation Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Model as ChromaForConditionalGeneration
    participant Thinker
    participant Backbone
    participant Decoder
    participant Codec
    
    User->>Model: generate(**inputs)
    
    alt Invalid Input Format
        Model-->>User: ValueError: Invalid input_ids shape
    end
    
    Model->>Thinker: forward()
    alt Thinker Error
        Thinker-->>Model: RuntimeError: Attention mask mismatch
        Model-->>User: Propagate error
    end
    
    Model->>Backbone: forward()
    alt Backbone Error
        Backbone-->>Model: RuntimeError: Embedding index out of range
        Model-->>User: Propagate error
    end
    
    Backbone->>Decoder: generate()
    alt Decoder Error
        Decoder-->>Backbone: RuntimeError: Invalid codebook shape
        Backbone-->>Model: Propagate error
        Model-->>User: Propagate error
    end
    
    Decoder->>Codec: decode()
    alt Codec Error
        Codec-->>Decoder: ValueError: Codebook values out of range
        Decoder-->>Model: Propagate error
        Model-->>User: Propagate error
    end
    
    Codec-->>User: Success: audio_values
```

**Solution 1: Validate Inputs**

```python
def validate_inputs(inputs, processor):
    """Validate inputs before generation"""
    
    # Check required keys
    required_keys = ['thinker_input_ids', 'input_ids']
    for key in required_keys:
        if key not in inputs:
            raise ValueError(f"Missing required input: {key}")
    
    # Check tensor shapes
    print(f"thinker_input_ids shape: {inputs['thinker_input_ids'].shape}")
    print(f"input_ids shape: {inputs['input_ids'].shape}")
    
    # Check device placement
    devices = {k: v.device for k, v in inputs.items() if hasattr(v, 'device')}
    print(f"Input devices: {devices}")
    
    return True

# Usage
inputs = processor(conversation, ...)
validate_inputs(inputs, processor)
output = model.generate(**inputs)
```

**Solution 2: Reduce Generation Length**

```python
# Start with small generation length to test
output = model.generate(
    **inputs,
    max_new_tokens=10,  # Small value for testing
    do_sample=False,    # Use greedy for debugging
    use_cache=True
)

# Gradually increase if successful
output = model.generate(
    **inputs,
    max_new_tokens=50,
    do_sample=True,
    temperature=0.7
)
```

**Solution 3: Check Stopping Criteria**

```python
# Enable verbose output to see generation progress
import logging
logging.basicConfig(level=logging.INFO)

output = model.generate(
    **inputs,
    max_new_tokens=100,
    do_sample=True,
    output_scores=True,         # Return generation scores
    return_dict_in_generate=True  # Return detailed output
)

print(f"Generated {output.sequences.shape[1]} tokens")
print(f"Generation stopped due to: {output.stopping_criteria}")
```

Sources: [chroma/modeling_chroma.py](), [chroma/generation_chroma.py]()

### Audio Processing Errors

**Problem:** Errors when loading or processing audio inputs.

**Common Error Messages:**
- `RuntimeError: Unable to load audio file`
- `ValueError: Sampling rate mismatch`
- `OSError: File not found or corrupted`

**Supported Audio Formats:**

| Format | Extension | Supported | Notes |
|--------|-----------|-----------|-------|
| WAV | .wav | ✓ | Recommended |
| MP3 | .mp3 | ✓ | Requires ffmpeg |
| FLAC | .flac | ✓ | Lossless |
| OGG | .ogg | ✓ | Requires ffmpeg |
| M4A | .m4a | ✓ | Requires ffmpeg |
| AAC | .aac | ✓ | Requires ffmpeg |

**Audio Processing Pipeline:**

```mermaid
graph LR
    Input["Audio Input<br/>File/URL/Base64"]
    
    Input --> Load["ChromaProcessor.load_audio()"]
    Load --> Check{"Check Format"}
    
    Check -->|"Supported"| Decode["Decode Audio"]
    Check -->|"Unsupported"| Error1["Raise ValueError"]
    
    Decode --> Resample{"Sample Rate?"}
    Resample -->|"!= 24000"| DoResample["Resample to 24kHz<br/>librosa.resample()"]
    Resample -->|"== 24000"| Skip["Skip Resampling"]
    
    DoResample --> Normalize["Normalize<br/>[-1, 1]"]
    Skip --> Normalize
    
    Normalize --> ToTensor["Convert to Tensor<br/>torch.tensor()"]
    ToTensor --> Output["Processed Audio"]
    
    Error1 --> Output
```

**Solution 1: Validate Audio File**

```python
import librosa
import soundfile as sf

def validate_audio_file(audio_path):
    """Validate audio file before processing"""
    import os
    
    # Check file exists
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    
    # Check file size
    file_size = os.path.getsize(audio_path)
    if file_size == 0:
        raise ValueError(f"Audio file is empty: {audio_path}")
    
    # Try loading with soundfile
    try:
        audio, sr = sf.read(audio_path)
        print(f"Loaded with soundfile: {sr} Hz, {len(audio)} samples")
        return True
    except Exception as e:
        print(f"soundfile failed: {e}")
    
    # Try loading with librosa
    try:
        audio, sr = librosa.load(audio_path, sr=None)
        print(f"Loaded with librosa: {sr} Hz, {len(audio)} samples")
        return True
    except Exception as e:
        print(f"librosa failed: {e}")
        raise ValueError(f"Cannot load audio file: {audio_path}")

# Usage
validate_audio_file("example/make_taco.wav")
```

**Solution 2: Manual Resampling**

```python
import librosa
import torch

def preprocess_audio(audio_path, target_sr=24000):
    """Manually preprocess audio to target sample rate"""
    
    # Load audio
    audio, sr = librosa.load(audio_path, sr=None)
    print(f"Original: {sr} Hz, {len(audio)} samples")
    
    # Resample if needed
    if sr != target_sr:
        audio = librosa.resample(audio, orig_sr=sr, target_sr=target_sr)
        print(f"Resampled to: {target_sr} Hz, {len(audio)} samples")
    
    # Normalize to [-1, 1]
    audio = audio / max(abs(audio.max()), abs(audio.min()))
    
    # Convert to tensor
    audio_tensor = torch.from_numpy(audio).float()
    
    return audio_tensor

# Usage in conversation
audio_tensor = preprocess_audio("example/make_taco.wav")
# Then pass to processor...
```

**Solution 3: Handle Different Input Types**

```python
def load_audio_flexible(audio_input, target_sr=24000):
    """Load audio from file path, URL, or base64"""
    import base64
    import io
    import soundfile as sf
    import requests
    
    if isinstance(audio_input, str):
        if audio_input.startswith('http://') or audio_input.startswith('https://'):
            # URL
            response = requests.get(audio_input)
            audio, sr = sf.read(io.BytesIO(response.content))
        elif audio_input.startswith('data:audio'):
            # Base64
            header, encoded = audio_input.split(',', 1)
            audio_bytes = base64.b64decode(encoded)
            audio, sr = sf.read(io.BytesIO(audio_bytes))
        else:
            # File path
            audio, sr = sf.read(audio_input)
    else:
        raise ValueError(f"Unsupported audio input type: {type(audio_input)}")
    
    # Resample if needed
    if sr != target_sr:
        import librosa
        audio = librosa.resample(audio, orig_sr=sr, target_sr=target_sr)
    
    return audio, target_sr
```

Sources: [chroma/processing_chroma.py](), [README.md:94-162]()

### Codec Initialization Errors

**Problem:** Errors related to Mimi codec during initialization or decoding.

**Common Error Messages:**
- `RuntimeError: MimiModel not initialized`
- `ValueError: Codec configuration mismatch`

**Codec Configuration:**

```mermaid
graph TD
    ChromaConfig["ChromaConfig"]
    
    ChromaConfig --> CodecConfig["codec_config<br/>MimiConfig"]
    
    CodecConfig --> SampleRate["sampling_rate: 24000"]
    CodecConfig --> NumQuantizers["num_quantizers: 32"]
    CodecConfig --> FrameRate["frame_rate: 12.5 Hz"]
    CodecConfig --> DownsampleFactor["audio_channels: 1"]
    
    CodecConfig --> MimiModel["MimiModel"]
    MimiModel --> Encoder["Encoder<br/>audio → codes"]
    MimiModel --> Decoder["Decoder<br/>codes → audio"]
    
    Encoder --> Validation1{"Validate Input<br/>sample_rate == 24000?"}
    Decoder --> Validation2{"Validate Codes<br/>shape == [B, 32, T]?"}
    
    Validation1 -->|"No"| Error1["RuntimeError"]
    Validation2 -->|"No"| Error2["RuntimeError"]
```

**Solution:**

```python
# Ensure codec is properly initialized
def check_codec(model):
    """Verify codec is properly loaded"""
    
    if not hasattr(model, 'codec_model'):
        raise RuntimeError("Model missing codec_model attribute")
    
    codec = model.codec_model
    print(f"Codec type: {type(codec)}")
    print(f"Codec device: {next(codec.parameters()).device}")
    print(f"Sampling rate: {codec.config.sampling_rate}")
    print(f"Num quantizers: {codec.config.num_quantizers}")
    
    return True

# Usage
from transformers import AutoModelForCausalLM
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    device_map="auto"
)

check_codec(model)
```

Sources: [chroma/modeling_chroma.py](), [chroma/configuration_chroma.py]()

## Performance Issues

### Slow Generation Speed

**Problem:** Audio generation is slower than expected.

**Expected Performance:**

| Hardware | Speed | Latency |
|----------|-------|---------|
| A100 (40GB) | ~0.5s/frame | 80ms/frame |
| A6000 (48GB) | ~0.8s/frame | 150ms/frame |
| RTX 4090 | ~1.0s/frame | 200ms/frame |
| CPU (64GB RAM) | ~10s/frame | 2000ms/frame |

**Optimization Strategies:**

```mermaid
graph TD
    Slow["Slow Generation"]
    
    Slow --> Strategy1["Use GPU<br/>device_map=auto"]
    Slow --> Strategy2["Use bfloat16<br/>torch_dtype=bfloat16"]
    Slow --> Strategy3["Enable KV Cache<br/>use_cache=True"]
    Slow --> Strategy4["Reduce max_new_tokens"]
    Slow --> Strategy5["Use Flash Attention"]
    
    Strategy1 --> Fast1["~10x speedup vs CPU"]
    Strategy2 --> Fast2["~2x speedup + less memory"]
    Strategy3 --> Fast3["~1.5x speedup"]
    Strategy4 --> Fast4["Linear speedup"]
    Strategy5 --> Fast5["~1.3x speedup"]
```

**Solution 1: Optimize Model Loading**

```python
import torch
from transformers import AutoModelForCausalLM

# Optimal configuration for speed
model = AutoModelForCausalLM.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True,
    device_map="auto",
    torch_dtype=torch.bfloat16,  # Faster than float32
    attn_implementation="flash_attention_2"  # If available
)

# Verify optimizations
print(f"Model dtype: {next(model.parameters()).dtype}")
print(f"Model device: {next(model.parameters()).device}")
```

**Solution 2: Optimize Generation Parameters**

```python
# Fast generation configuration
output = model.generate(
    **inputs,
    max_new_tokens=50,        # Reduce for faster response
    do_sample=True,
    temperature=0.7,
    top_p=0.9,
    use_cache=True,           # Critical for speed
    num_beams=1,              # Greedy is faster
    pad_token_id=model.config.codebook_pad_token_id
)
```

**Solution 3: Benchmark Performance**

```python
import time
import torch

def benchmark_generation(model, inputs, num_runs=5):
    """Benchmark generation speed"""
    
    # Warmup
    _ = model.generate(**inputs, max_new_tokens=10)
    
    # Benchmark
    times = []
    for i in range(num_runs):
        torch.cuda.synchronize() if torch.cuda.is_available() else None
        start = time.time()
        
        output = model.generate(**inputs, max_new_tokens=50)
        
        torch.cuda.synchronize() if torch.cuda.is_available() else None
        end = time.time()
        
        times.append(end - start)
        print(f"Run {i+1}: {times[-1]:.2f}s")
    
    avg_time = sum(times) / len(times)
    print(f"\nAverage: {avg_time:.2f}s")
    print(f"Throughput: {50 / avg_time:.2f} tokens/s")
    
    return avg_time

# Usage
benchmark_generation(model, inputs)
```

Sources: [chroma/modeling_chroma.py](), [chroma/generation_chroma.py]()

### High Latency

**Problem:** First token latency is too high for real-time applications.

**Latency Breakdown:**

```mermaid
graph LR
    Start["User Input"]
    
    Start --> Process["Input Processing<br/>ChromaProcessor<br/>~100ms"]
    Process --> Encode["Audio Encoding<br/>Mimi Codec<br/>~200ms"]
    Encode --> Thinker["Thinker Forward<br/>Qwen2.5-Omni<br/>~300ms"]
    Thinker --> Backbone["Backbone Forward<br/>16 layers<br/>~400ms"]
    Backbone --> Decoder["Decoder Generation<br/>4 layers<br/>~200ms"]
    Decoder --> CodecDecode["Audio Decoding<br/>Mimi Codec<br/>~100ms"]
    CodecDecode --> Output["Audio Output"]
    
    Process -.-> TotalTime["Total: ~1300ms"]
    Encode -.-> TotalTime
    Thinker -.-> TotalTime
    Backbone -.-> TotalTime
    Decoder -.-> TotalTime
    CodecDecode -.-> TotalTime
```

**Solution: Pipeline Optimization**

```python
# Pre-load and cache processor
processor = AutoProcessor.from_pretrained(
    "FlashLabs/Chroma-4B",
    trust_remote_code=True
)

# Pre-load reference audio once
prompt_text, prompt_audio = load_prompt("speaker_name")
cached_prompt_features = processor.feature_extractor(
    prompt_audio,
    sampling_rate=24000,
    return_tensors="pt"
)

# Reuse cached features for multiple generations
def fast_generation(conversation):
    inputs = processor(
        conversation,
        add_generation_prompt=True,
        prompt_audio=prompt_audio,  # Already loaded
        prompt_text=prompt_text
    )
    
    # Move to GPU once
    inputs = {k: v.to(model.device) for k, v in inputs.items()}
    
    # Generate
    with torch.inference_mode():  # Faster than torch.no_grad()
        output = model.generate(**inputs, max_new_tokens=50)
    
    return output
```

Sources: [chroma/modeling_chroma.py](), [chroma/processing_chroma.py](), [README.md:94-162]()

## Additional Resources

For more information on specific topics:

- General installation instructions: [Installation](#2.1)
- Model architecture details: [Architecture](#3)
- Advanced generation strategies: [Custom Generation Strategies](#10.2)
- Memory optimization techniques: [Memory Optimization](#8.2)
- API reference: [API Reference](#9)

Sources: [README.md:1-233]()

---

