<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 12 Troubleshooting · fetched 2026-11-18 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page covers common issues, error messages, and solutions when installing, configuring, or running Qwen3-ASR. Each section includes specific error patterns, diagnostic steps, and resolution strategies. For information about proper installation procedures, see [Installation](#2). For guidance on fine-tuning issues, see [Fine-tuning](#8). For deployment problems, see [Deployment](#9).

---

## Common Error Categories

The following table summarizes the primary categories of issues users encounter:

| Category | Typical Symptoms | Related Components |
|----------|------------------|-------------------|
| **Environment** | Import errors, version conflicts | Python packages, CUDA, dependencies |
| **Memory** | OOM errors, CUDA out of memory | GPU allocation, batch sizes, model loading |
| **Audio Processing** | Format errors, sample rate warnings | librosa, soundfile, sox |
| **Model Loading** | Download failures, checkpoint errors | HuggingFace/ModelScope, transformers |
| **Backend** | vLLM errors, device mapping issues | vLLM, transformers, CUDA_VISIBLE_DEVICES |
| **API Server** | Connection refused, timeout errors | Flask, Gradio, vLLM serve |
| **Inference** | Wrong output, language detection issues | Qwen3ASRModel.transcribe, ForcedAligner |

---

## Installation and Environment Issues

### FlashAttention Installation Failures

**Symptoms:**
```
ERROR: Could not build wheels for flash-attn
ninja: build stopped: subcommand failed.
```

**Cause:** FlashAttention requires significant RAM during compilation (approximately 96GB) or insufficient CPU cores for parallel compilation.

**Solutions:**

1. **Limit compilation parallelism** if you have < 96GB RAM:
   ```bash
   MAX_JOBS=4 pip install -U flash-attn --no-build-isolation
   ```

2. **Skip FlashAttention** if installation fails:
   - FlashAttention is optional for the transformers backend
   - Comment out `attn_implementation="flash_attention_2"` in your code
   - Performance will be reduced but functionality remains

3. **Use Docker image** which includes pre-compiled FlashAttention:
   ```bash
   docker pull qwenllm/qwen3-asr:cu128
   ```

**Code References:**
- [README.md:130-142]() - FlashAttention installation instructions
- [docker/Dockerfile-qwen3-asr-cu128:39-57]() - Pre-bundled FlashAttention in Docker

---

### vLLM Import Errors

**Symptoms:**
```python
ImportError: cannot import name 'LLM' from 'vllm'
ModuleNotFoundError: No module named 'vllm'
```

**Cause:** vLLM optional dependency not installed, or installation method does not include vLLM support.

**Solutions:**

1. **Install with vLLM support:**
   ```bash
   pip install -U "qwen-asr[vllm]"
   ```

2. **Verify installation:**
   ```python
   import vllm
   print(vllm.__version__)  # Should be 0.14.0
   ```

3. **Use transformers backend instead** if vLLM is not required:
   ```python
   model = Qwen3ASRModel.from_pretrained(...)  # No vLLM needed
   ```

**Code References:**
- [pyproject.toml:36-39]() - Optional vLLM dependency definition
- [README.md:114-118]() - Installation instructions for vLLM backend

---

### CUDA Version Mismatches

**Symptoms:**
```
RuntimeError: CUDA error: no kernel image is available for execution
CUDA version mismatch
```

**Cause:** PyTorch CUDA version incompatible with system CUDA drivers or compiled extensions.

**Diagnostic Steps:**

1. Check CUDA versions:
   ```bash
   nvidia-smi  # Shows driver CUDA version
   python -c "import torch; print(torch.version.cuda)"  # PyTorch CUDA version
   ```

2. Verify GPU visibility:
   ```bash
   python -c "import torch; print(torch.cuda.is_available())"
   python -c "import torch; print(torch.cuda.device_count())"
   ```

**Solutions:**

1. **Use Docker image** which bundles compatible versions:
   - [docker/Dockerfile-qwen3-asr-cu128:1-5]() - Uses CUDA 12.8.0 base image

2. **Reinstall PyTorch** matching your CUDA version:
   ```bash
   # For CUDA 12.1
   pip install torch --index-url https://download.pytorch.org/whl/cu121
   ```

3. **Update NVIDIA drivers** to support newer CUDA:
   - Minimum driver version varies by CUDA (check NVIDIA documentation)

---

### Python Version Compatibility

**Symptoms:**
```
ERROR: Package requires Python >=3.9
SyntaxError in library code
```

**Cause:** Python version < 3.9 or incompatible with specific dependencies.

**Solution:**

Create a compatible environment:
```bash
conda create -n qwen3-asr python=3.12 -y
conda activate qwen3-asr
pip install -U qwen-asr
```

**Code References:**
- [pyproject.toml:10-17]() - Python version requirements (>=3.9)
- [README.md:101-106]() - Environment setup instructions

---

## Memory and GPU Issues

### GPU Out of Memory (OOM)

**Symptoms:**
```
torch.cuda.OutOfMemoryError: CUDA out of memory
RuntimeError: CUDA out of memory. Tried to allocate X MiB
```

**Cause:** Model size + batch size + intermediate activations exceed GPU memory.

**Diagnostic Diagram:**

```mermaid
graph TB
    OOM["GPU Out of Memory"]
    
    OOM --> CheckModel["Check Model Size"]
    OOM --> CheckBatch["Check Batch Size"]
    OOM --> CheckAlloc["Check GPU Allocation"]
    
    CheckModel --> Model17["Qwen3-ASR-1.7B<br/>~3.4GB FP16"]
    CheckModel --> Model06["Qwen3-ASR-0.6B<br/>~1.2GB FP16"]
    CheckModel --> Aligner["ForcedAligner-0.6B<br/>~1.2GB FP16"]
    
    CheckBatch --> InfBatch["max_inference_batch_size"]
    CheckBatch --> MaxTokens["max_new_tokens"]
    
    CheckAlloc --> VLLM["vLLM:<br/>gpu_memory_utilization"]
    CheckAlloc --> TF["Transformers:<br/>device_map"]
    
    InfBatch --> Solution1["Reduce batch size<br/>8 -> 4 -> 1"]
    MaxTokens --> Solution2["Reduce max_new_tokens<br/>4096 -> 1024 -> 256"]
    VLLM --> Solution3["Reduce gpu_memory_utilization<br/>0.9 -> 0.7 -> 0.5"]
    TF --> Solution4["Use smaller model<br/>1.7B -> 0.6B"]
```

**Solutions:**

1. **Reduce batch size in transformers backend:**
   ```python
   model = Qwen3ASRModel.from_pretrained(
       "Qwen/Qwen3-ASR-1.7B",
       max_inference_batch_size=4,  # Default: 32, reduce to 4 or 1
       max_new_tokens=256,  # Reduce for shorter audio
   )
   ```
   - [README.md:159]() - `max_inference_batch_size` parameter

2. **Reduce GPU memory utilization in vLLM backend:**
   ```python
   model = Qwen3ASRModel.LLM(
       model="Qwen/Qwen3-ASR-1.7B",
       gpu_memory_utilization=0.5,  # Default: 0.9, reduce to 0.5
       max_inference_batch_size=32,  # Reduce if still OOM
   )
   ```
   - [README.md:219]() - `gpu_memory_utilization` parameter

3. **Use smaller model variant:**
   - Switch from `Qwen3-ASR-1.7B` to `Qwen3-ASR-0.6B`
   - Reduces memory footprint by ~60%

4. **Disable forced aligner** if timestamps not needed:
   ```python
   # Don't pass forced_aligner parameter
   model = Qwen3ASRModel.from_pretrained("Qwen/Qwen3-ASR-1.7B")
   results = model.transcribe(audio, return_time_stamps=False)
   ```

5. **Use dtype=torch.float16** if not using bfloat16:
   - Saves 50% memory compared to float32
   - Most GPUs support float16

**Code References:**
- [README.md:154-170]() - Transformers backend memory parameters
- [README.md:212-240]() - vLLM backend memory configuration

---

### vLLM Multiprocessing "spawn" Error

**Symptoms:**
```python
RuntimeError: 
        An attempt has been made to start a new process before the
        current process has finished its bootstrapping phase.
```

**Cause:** vLLM uses multiprocessing which requires code to be under `if __name__ == '__main__':` guard in Python scripts.

**Solution:**

Always wrap vLLM code:
```python
import torch
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':  # Required for vLLM
    model = Qwen3ASRModel.LLM(
        model="Qwen/Qwen3-ASR-1.7B",
        gpu_memory_utilization=0.7,
    )
    results = model.transcribe(audio="path/to/audio.wav")
```

**Code References:**
- [README.md:210-216]() - vLLM spawn error warning

---

## Audio Processing Issues

### Unsupported Audio Format

**Symptoms:**
```
RuntimeError: Error opening audio file
soundfile.LibsndfileError: Format not recognized
```

**Cause:** Audio format not supported by librosa/soundfile, or corrupted audio file.

**Audio Format Flow Diagram:**

```mermaid
graph LR
    Input["Audio Input"]
    
    Input --> URL["URL String"]
    Input --> Base64["Base64 String"]
    Input --> Path["File Path"]
    Input --> Array["np.ndarray tuple"]
    
    URL --> Download["HTTP Download"]
    Base64 --> Decode["Base64 Decode"]
    Path --> Load["soundfile.read"]
    Array --> Direct["Direct Use"]
    
    Download --> Resample["Resample to 16kHz"]
    Decode --> Resample
    Load --> Resample
    Direct --> Resample
    
    Resample --> Success["Audio Array<br/>16kHz PCM"]
    
    Load --> Error1["LibsndfileError"]
    Download --> Error2["HTTPError"]
    Decode --> Error3["DecodeError"]
    
    Error1 --> Format["Check format:<br/>WAV, FLAC, MP3"]
    Error2 --> Network["Check URL accessibility"]
    Error3 --> Encoding["Check base64 encoding"]
```

**Solutions:**

1. **Convert to supported format** using ffmpeg:
   ```bash
   ffmpeg -i input.m4a -ar 16000 -ac 1 output.wav
   ```

2. **Check file integrity:**
   ```bash
   ffmpeg -v error -i audio.wav -f null -
   ```

3. **Use URL or base64** if local file has issues:
   ```python
   import base64
   with open("audio.wav", "rb") as f:
       audio_b64 = base64.b64encode(f.read()).decode()
   results = model.transcribe(audio=audio_b64)
   ```

4. **Manually load and resample:**
   ```python
   import librosa
   import numpy as np
   
   audio, sr = librosa.load("audio.mp3", sr=16000, mono=True)
   results = model.transcribe(audio=(audio, sr))
   ```

**Supported Formats:**
- WAV (recommended)
- FLAC
- MP3
- OGG
- Most formats supported by ffmpeg/soundfile

**Code References:**
- [README.md:148-206]() - Audio input format examples
- [pyproject.toml:28-30]() - Audio processing dependencies (librosa, soundfile, sox)

---

### Sample Rate Warnings

**Symptoms:**
```
Warning: Audio sample rate is 44100Hz, resampling to 16000Hz
UserWarning: Resampling audio from X Hz to 16000 Hz
```

**Cause:** Input audio sample rate != 16000 Hz (model requirement).

**Solution:**

This is typically **not an error** - the system automatically resamples. However, for best quality:

1. **Pre-resample audio** to 16kHz:
   ```bash
   sox input.wav -r 16000 output.wav
   ```

2. **Use librosa to load at 16kHz:**
   ```python
   audio, sr = librosa.load("audio.wav", sr=16000)
   results = model.transcribe(audio=(audio, sr))
   ```

---

## Model Loading and Download Issues

### Model Download Failures

**Symptoms:**
```
requests.exceptions.ConnectionError
OSError: Unable to download model from HuggingFace
```

**Cause:** Network issues, firewall blocking, or HuggingFace/ModelScope service unavailable.

**Solutions:**

1. **Use ModelScope** (recommended for Mainland China):
   ```bash
   pip install -U modelscope
   modelscope download --model Qwen/Qwen3-ASR-1.7B --local_dir ./Qwen3-ASR-1.7B
   ```
   
   Then use local path:
   ```python
   model = Qwen3ASRModel.from_pretrained("./Qwen3-ASR-1.7B")
   ```

2. **Use HuggingFace CLI** with retry:
   ```bash
   pip install -U "huggingface_hub[cli]"
   huggingface-cli download Qwen/Qwen3-ASR-1.7B --local-dir ./Qwen3-ASR-1.7B
   ```

3. **Set HuggingFace mirror** (for China):
   ```bash
   export HF_ENDPOINT=https://hf-mirror.com
   ```

4. **Check available disk space:**
   ```bash
   df -h  # Models are 1-4GB each
   ```

**Code References:**
- [README.md:81-94]() - Manual model download instructions

---

### Checkpoint Format Errors

**Symptoms:**
```
KeyError: 'model.layers.0.self_attn.q_proj.weight'
RuntimeError: Error loading checkpoint
```

**Cause:** Incompatible checkpoint format, corrupted download, or wrong model architecture.

**Solutions:**

1. **Re-download model:**
   ```bash
   rm -rf ./Qwen3-ASR-1.7B
   modelscope download --model Qwen/Qwen3-ASR-1.7B --local_dir ./Qwen3-ASR-1.7B
   ```

2. **Check transformers version:**
   ```bash
   pip show transformers  # Should be 4.57.6
   pip install transformers==4.57.6
   ```

3. **Verify checkpoint integrity:**
   ```python
   from transformers import AutoConfig
   config = AutoConfig.from_pretrained("Qwen/Qwen3-ASR-1.7B")
   print(config)
   ```

**Code References:**
- [pyproject.toml:23]() - transformers version requirement (4.57.6)

---

## Backend-Specific Issues

### vLLM CUDA Device Selection

**Symptoms:**
```
RuntimeError: vLLM doesn't recognize device_map="cuda:0"
All GPUs used when only wanted GPU 1
```

**Cause:** vLLM uses `CUDA_VISIBLE_DEVICES` environment variable instead of `device_map` parameter.

**Solution:**

For CLI demos:
```bash
# Use GPU 1 only
qwen-asr-demo \
  --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
  --backend vllm \
  --cuda-visible-devices 1
```

For Python code:
```python
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "1"  # Set before importing vllm

from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(model="Qwen/Qwen3-ASR-1.7B")
```

**Code References:**
- [README.md:381-391]() - CUDA device selection for demos

---

### Transformers Device Mapping Issues

**Symptoms:**
```
RuntimeError: Expected all tensors to be on the same device
CUDA kernel errors: an illegal memory access was encountered
```

**Cause:** Model and input tensors on different devices.

**Solution:**

Ensure consistent device mapping:
```python
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    device_map="cuda:0",  # Explicit device
    dtype=torch.bfloat16,
)

# Or use auto device mapping
model = Qwen3ASRModel.from_pretrained(
    "Qwen/Qwen3-ASR-1.7B",
    device_map="auto",  # Automatic distribution
)
```

**Code References:**
- [README.md:154-161]() - device_map parameter in from_pretrained

---

## API Server and Demo Issues

### Gradio Port Binding Failures

**Symptoms:**
```
OSError: [Errno 98] Address already in use
Cannot bind to 0.0.0.0:8000
```

**Cause:** Port already in use by another process.

**Solutions:**

1. **Find and kill process:**
   ```bash
   lsof -i :8000
   kill -9 <PID>
   ```

2. **Use different port:**
   ```bash
   qwen-asr-demo --port 8001
   ```

3. **Check port availability:**
   ```bash
   netstat -tuln | grep 8000
   ```

---

### Browser Microphone Permission Issues

**Symptoms:**
```
NotAllowedError: Permission denied
Microphone access blocked
```

**Cause:** Browser security policy requires HTTPS for microphone access when not on localhost.

**Solution:**

Use HTTPS with SSL certificates:

1. **Generate self-signed certificate:**
   ```bash
   openssl req -x509 -newkey rsa:2048 \
     -keyout key.pem -out cert.pem \
     -days 365 -nodes \
     -subj "/CN=localhost"
   ```

2. **Launch with SSL:**
   ```bash
   qwen-asr-demo \
     --asr-checkpoint Qwen/Qwen3-ASR-1.7B \
     --ssl-certfile cert.pem \
     --ssl-keyfile key.pem \
     --no-ssl-verify
   ```

3. **Access via HTTPS:**
   ```
   https://<your-ip>:8000
   ```

**Code References:**
- [README.md:407-431]() - HTTPS configuration for Gradio demo

---

### vLLM Server Connection Issues

**Symptoms:**
```
requests.exceptions.ConnectionError: Connection refused
curl: (7) Failed to connect to localhost port 8000
```

**Cause:** Server not binding to accessible interface or incorrect host/port.

**Diagnostic Steps:**

```mermaid
graph TB
    ConnError["Connection Refused"]
    
    ConnError --> CheckServer["Is server running?"]
    ConnError --> CheckHost["Check host binding"]
    ConnError --> CheckPort["Check port"]
    
    CheckServer --> PS["ps aux | grep qwen-asr-serve"]
    CheckServer --> Logs["Check server logs"]
    
    CheckHost --> Local["127.0.0.1<br/>Localhost only"]
    CheckHost --> All["0.0.0.0<br/>All interfaces"]
    
    Local --> Fix1["Change to --host 0.0.0.0"]
    All --> OK["Should work remotely"]
    
    CheckPort --> Verify["lsof -i :8000"]
    Verify --> Wrong["Wrong port"]
    Wrong --> Fix2["Match client port<br/>to server port"]
```

**Solutions:**

1. **Bind to all interfaces:**
   ```bash
   qwen-asr-serve Qwen/Qwen3-ASR-1.7B \
     --host 0.0.0.0 \  # Not 127.0.0.1
     --port 8000
   ```

2. **Test server accessibility:**
   ```bash
   # From server machine
   curl http://localhost:8000/health
   
   # From remote machine
   curl http://<server-ip>:8000/health
   ```

3. **Check Docker port mapping** if using Docker:
   ```bash
   docker run --gpus all -p 8000:80 ...  # Host:Container
   # Server inside must bind to 0.0.0.0:80
   ```

**Code References:**
- [README.md:243-247]() - Server host/port configuration
- [docker/Dockerfile-qwen3-asr-cu128:61]() - Docker exposes port 80

---

## Inference and Output Issues

### Incorrect Language Detection

**Symptoms:**
- Transcription in wrong language
- Mixed language output
- Language code doesn't match audio

**Cause:** Automatic language detection chooses wrong language for ambiguous audio.

**Solution:**

Force specific language:
```python
results = model.transcribe(
    audio="audio.wav",
    language="Chinese",  # Force language instead of None
)

# For batch processing with mixed languages
results = model.transcribe(
    audio=["audio_zh.wav", "audio_en.wav", "audio_ja.wav"],
    language=["Chinese", "English", "Japanese"],
)
```

**Supported Language Names:**
- Chinese (zh)
- English (en)
- Cantonese (yue)
- Japanese (ja)
- Korean (ko)
- And 47 more languages (see [README.md:76-79]())

**Code References:**
- [README.md:165]() - Language parameter in transcribe
- [README.md:198]() - Batch language forcing

---

### Timestamp Generation Failures

**Symptoms:**
```
AttributeError: 'TranscriptionResult' object has no attribute 'time_stamps'
time_stamps returns None or empty list
```

**Cause:** ForcedAligner not initialized or language not supported by aligner.

**Solutions:**

1. **Initialize ForcedAligner:**
   ```python
   model = Qwen3ASRModel.from_pretrained(
       "Qwen/Qwen3-ASR-1.7B",
       forced_aligner="Qwen/Qwen3-ForcedAligner-0.6B",  # Required
       forced_aligner_kwargs=dict(
           dtype=torch.bfloat16,
           device_map="cuda:0",
       ),
   )
   
   results = model.transcribe(
       audio="audio.wav",
       return_time_stamps=True,  # Required
   )
   ```

2. **Check language support:**
   - ForcedAligner supports: Chinese, English, Cantonese, French, German, Italian, Japanese, Korean, Portuguese, Russian, Spanish
   - [README.md:79]() - Supported languages table

3. **Verify FlashAttention installed** for better aligner performance:
   ```bash
   pip show flash-attn
   ```

**Code References:**
- [README.md:172-204]() - Timestamp generation example
- [README.md:289-314]() - ForcedAligner direct usage

---

### Streaming Inference Errors

**Symptoms:**
```
AttributeError: 'Qwen3ASRModel' object has no attribute 'transcribe_stream'
Streaming not working with transformers backend
```

**Cause:** Streaming only supported with vLLM backend.

**Solution:**

Use vLLM backend for streaming:
```python
from qwen_asr import Qwen3ASRModel

if __name__ == '__main__':
    model = Qwen3ASRModel.LLM(  # Must use .LLM()
        model="Qwen/Qwen3-ASR-1.7B",
    )
    
    # Streaming transcription
    for chunk in model.transcribe_stream(
        audio="audio.wav",
        language="Chinese",
        chunk_size=4.0,  # 4 second chunks
    ):
        print(chunk.text, end="", flush=True)
```

**Limitations:**
- Streaming doesn't support batch inference
- Streaming doesn't support timestamp generation
- Only available with vLLM backend

**Code References:**
- [README.md:285-287]() - Streaming inference note
- [README.md:433-445]() - Streaming demo

---

## Docker-Specific Issues

### Docker GPU Access

**Symptoms:**
```
docker: Error response from daemon: could not select device driver "" with capabilities: [[gpu]]
RuntimeError: No CUDA GPUs are available inside container
```

**Cause:** NVIDIA Container Toolkit not installed or Docker not configured to use GPUs.

**Solutions:**

1. **Install NVIDIA Container Toolkit:**
   ```bash
   # Follow: https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html
   distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
   curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
   curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
     sudo tee /etc/apt/sources.list.d/nvidia-docker.list
   sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
   sudo systemctl restart docker
   ```

2. **Verify GPU access:**
   ```bash
   docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu22.04 nvidia-smi
   ```

3. **Use --gpus flag:**
   ```bash
   docker run --gpus all qwenllm/qwen3-asr:cu128
   # Or specific GPU: --gpus '"device=0"'
   ```

**Code References:**
- [README.md:580-608]() - Docker usage instructions

---

### Docker Volume Mount Issues

**Symptoms:**
```
Permission denied when accessing /data/shared/Qwen3-ASR
Files not persisting after container stops
```

**Cause:** Volume not mounted or permission issues.

**Solution:**

Proper volume mounting:
```bash
LOCAL_WORKDIR=/path/to/your/workspace
docker run --gpus all \
    --mount type=bind,source=$LOCAL_WORKDIR,target=/data/shared/Qwen3-ASR \
    --shm-size=4gb \  # Important for shared memory
    qwenllm/qwen3-asr:cu128
```

**Code References:**
- [README.md:584-595]() - Docker volume mounting example
- [docker/Dockerfile-qwen3-asr-cu128:37]() - Working directory in Docker

---

## Fine-tuning Issues

### Training Data Format Errors

**Symptoms:**
```
JSONDecodeError: Expecting property name enclosed in double quotes
KeyError: 'audio_path' or 'text' not found in data
```

**Cause:** Incorrect JSONL format for training data.

**Solution:**

Correct JSONL format (one JSON object per line):
```json
{"audio_path": "/path/to/audio1.wav", "text": "English transcript here."}
{"audio_path": "/path/to/audio2.wav", "text": "Chinese中文转录。"}
{"audio_path": "/path/to/audio3.wav", "text": "Cantonese粵語轉錄。"}
```

**Requirements:**
- Each line must be valid JSON
- Required fields: `audio_path`, `text`
- Audio path can be absolute or relative
- Text should match actual transcription

**Code References:**
- [README.md:573-575]() - Fine-tuning reference

---

### Multi-GPU Training Issues

**Symptoms:**
```
RuntimeError: Default process group has not been initialized
torch.distributed not available
```

**Cause:** Distributed training not properly initialized.

**Solution:**

Use torchrun for multi-GPU:
```bash
# Single GPU
python finetuning/qwen3_asr_sft.py --config config.yaml

# Multi-GPU (e.g., 4 GPUs)
torchrun --nproc_per_node=4 finetuning/qwen3_asr_sft.py --config config.yaml
```

**Code References:**
- [README.md:573-575]() - Fine-tuning instructions

---

## Diagnostic Commands

### System Health Check

Run these commands to diagnose your setup:

```bash
# 1. Check Python and packages
python --version
pip list | grep -E "(qwen-asr|transformers|torch|vllm)"

# 2. Check CUDA and GPU
nvidia-smi
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
python -c "import torch; print(f'GPU count: {torch.cuda.device_count()}')"

# 3. Check model accessibility
python -c "from transformers import AutoConfig; print(AutoConfig.from_pretrained('Qwen/Qwen3-ASR-1.7B'))"

# 4. Test audio processing
python -c "import librosa; import soundfile; print('Audio libs OK')"

# 5. Test qwen-asr import
python -c "from qwen_asr import Qwen3ASRModel; print('Import OK')"
```

---

## Error Message Reference Table

| Error Pattern | Likely Cause | Quick Fix | Section |
|---------------|--------------|-----------|---------|
| `CUDA out of memory` | Batch size too large | Reduce `max_inference_batch_size` | [Memory Issues](#gpu-out-of-memory-oom) |
| `ModuleNotFoundError: No module named 'vllm'` | vLLM not installed | `pip install "qwen-asr[vllm]"` | [vLLM Import Errors](#vllm-import-errors) |
| `spawn` error with vLLM | Missing `if __name__ == '__main__':` | Add guard | [vLLM Multiprocessing](#vllm-multiprocessing-spawn-error) |
| `LibsndfileError` | Unsupported audio format | Convert to WAV | [Unsupported Audio Format](#unsupported-audio-format) |
| `ConnectionError` downloading model | Network/firewall issue | Use ModelScope or manual download | [Model Download Failures](#model-download-failures) |
| `Address already in use` | Port conflict | Use different port | [Port Binding Failures](#gradio-port-binding-failures) |
| `NotAllowedError` microphone | HTTPS required | Use SSL certificates | [Browser Microphone Permission](#browser-microphone-permission-issues) |
| No `time_stamps` attribute | ForcedAligner not initialized | Add `forced_aligner` parameter | [Timestamp Generation](#timestamp-generation-failures) |
| `ninja: build stopped` | FlashAttention compilation failed | Use `MAX_JOBS=4` | [FlashAttention Installation](#flashattention-installation-failures) |

---

## Getting Additional Help

If your issue is not covered here:

1. **Search GitHub Issues:** Check existing issues at https://github.com/QwenLM/Qwen3-ASR/issues
2. **GitHub Discussions:** Ask questions in the Q&A section (see [Discussion Forums](#11.2))
3. **Report Bugs:** Use the bug report template (see [Reporting Issues](#11.1))
4. **Provide diagnostics:** Always include:
   - Full error traceback
   - Output of diagnostic commands above
   - Python version, CUDA version, GPU model
   - Minimal reproducible code

**Sources:**
- [README.md]() - All documentation references
- [pyproject.toml]() - Dependency specifications
- [docker/Dockerfile-qwen3-asr-cu128]() - Docker configuration

---

