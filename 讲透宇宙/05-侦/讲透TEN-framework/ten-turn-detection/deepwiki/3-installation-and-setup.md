<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-turn-detection · page 3 Installation and Setup · fetched 2026-11-25 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



This page provides comprehensive instructions for installing TEN Turn Detection, setting up dependencies, and acquiring the model weights. It covers system requirements, dependency installation, and model acquisition methods to prepare your environment for inference.

For step-by-step instructions on running your first inference after setup, see the [Quick Start Guide](#3.1). For details on the model architecture and implementation, see [Model Details](#4).

---

## System Requirements

TEN Turn Detection requires specific hardware and software configurations to function correctly.

### Hardware Requirements

| Component | Requirement | Details |
|-----------|------------|---------|
| **GPU** | CUDA-compatible | Model runs on GPU via `model.cuda()` [inference.py:52]() |
| **GPU Memory** | Minimum 8GB VRAM recommended | Qwen2.5-7B model with bfloat16 precision |
| **System RAM** | 16GB+ recommended | Model loading and tokenization overhead |
| **Storage** | ~15GB available | Model weights and cache storage |

### Software Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| **Python** | 3.8 or higher | Runtime environment |
| **PyTorch** | >= 2.0.0 | Deep learning framework |
| **Transformers** | >= 4.45.0 | Model loading and tokenization |
| **CUDA** | 11.0+ | GPU acceleration |
| **Git** | Any recent version | Repository cloning |
| **Git LFS** | Optional | Large file download (alternative method) |

Sources: [README.md:139-145](), [inference.py:44-52]()

---

## Installation Workflow

The following diagram illustrates the complete installation process from repository acquisition to environment readiness:

```mermaid
flowchart TD
    Start(["User Begins Installation"]) --> CheckPython{"Python 3.8+<br/>Installed?"}
    
    CheckPython -->|No| InstallPython["Install Python 3.8+"]
    CheckPython -->|Yes| CheckCUDA{"CUDA-compatible<br/>GPU Available?"}
    
    InstallPython --> CheckCUDA
    
    CheckCUDA -->|No| Warning["Warning: CPU inference<br/>not supported"]
    CheckCUDA -->|Yes| CloneRepo["git clone<br/>github.com/TEN-framework/<br/>ten-turn-detection"]
    
    Warning --> CloneRepo
    
    CloneRepo --> InstallDeps["pip install<br/>transformers>=4.45.0<br/>torch>=2.0.0"]
    
    InstallDeps --> VerifyImports{"Import Test:<br/>transformers,<br/>torch.cuda"}
    
    VerifyImports -->|Fails| TroubleshootDeps["Troubleshoot<br/>Dependencies"]
    VerifyImports -->|Success| ModelChoice{"Model Acquisition<br/>Method?"}
    
    TroubleshootDeps --> InstallDeps
    
    ModelChoice -->|"Auto (Recommended)"| AutoDownload["HuggingFace<br/>Auto-Download<br/>On First Run"]
    ModelChoice -->|"Git LFS"| GitLFS["git lfs install<br/>git clone huggingface.co/<br/>TEN-framework/TEN_Turn_Detection"]
    ModelChoice -->|"Python Hub"| HubDownload["from huggingface_hub<br/>import snapshot_download"]
    
    AutoDownload --> Ready(["Environment Ready<br/>for Inference"])
    GitLFS --> Ready
    HubDownload --> Ready
```

Sources: [README.md:139-173](), [inference.py:1-110]()

---

## Repository Installation

### Cloning the Repository

Clone the TEN Turn Detection repository to your local machine:

```bash
git clone https://github.com/TEN-framework/ten-turn-detection.git
cd ten-turn-detection
```

### Repository Structure

After cloning, the repository contains the following key files:

| Path | Purpose |
|------|---------|
| `inference.py` | Main inference script and CLI entrypoint [inference.py:1-110]() |
| `README.md` | Comprehensive documentation and usage guide [README.md:1-254]() |
| `TEN-Turn-TestSet/` | Test dataset with three classification files |
| `TEN-Turn-TestSet/finished.txt` | Examples of complete utterances |
| `TEN-Turn-TestSet/unfinished.txt` | Examples of incomplete utterances |
| `TEN-Turn-TestSet/wait.txt` | Examples of pause requests |
| `LICENSE` | Apache 2.0 license with additional terms |
| `images/` | Visual assets including turn detection diagram |

Sources: [README.md:1-254]()

---

## Python Dependencies Installation

### Core Dependencies

TEN Turn Detection requires two primary Python packages:

**Transformers Library (>= 4.45.0)**
- Provides `AutoTokenizer` and `AutoModelForCausalLM` classes [inference.py:12]()
- Handles model loading from HuggingFace Hub [inference.py:44-49]()
- Manages tokenization with `apply_chat_template()` [inference.py:71-75]()

**PyTorch (>= 2.0.0)**
- Enables GPU acceleration via CUDA [inference.py:52]()
- Provides tensor operations and model inference [inference.py:77-89]()
- Supports bfloat16 precision for memory efficiency [inference.py:47]()

### Installation Commands

```bash
pip install "transformers>=4.45.0"
pip install "torch>=2.0.0"
```

For GPU support with CUDA, use the PyTorch installation command specific to your CUDA version:

```bash
# Example for CUDA 11.8
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

### Dependency Verification

Verify your installation by checking imports and GPU availability:

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

# Verify PyTorch installation
print(f"PyTorch version: {torch.__version__}")

# Verify CUDA availability
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A'}")

# Verify transformers installation
import transformers
print(f"Transformers version: {transformers.__version__}")
```

Expected output should show CUDA availability as `True` and list your GPU device.

Sources: [README.md:143-144](), [inference.py:11-12](), [inference.py:44-52]()

---

## Model Acquisition

The TEN Turn Detection model (`TEN-framework/TEN_Turn_Detection`) is hosted on HuggingFace Model Hub and must be acquired before running inference. Three methods are available, each with different use cases.

### Model Acquisition Flow

```mermaid
flowchart LR
    ModelHub["HuggingFace Model Hub<br/>TEN-framework/TEN_Turn_Detection<br/>~14GB model weights"]
    
    subgraph "Acquisition Methods"
        Method1["Method 1:<br/>Auto-Download<br/>(Recommended)"]
        Method2["Method 2:<br/>Git LFS Clone"]
        Method3["Method 3:<br/>snapshot_download()"]
    end
    
    subgraph "Local Storage"
        Cache["HuggingFace Cache<br/>~/.cache/huggingface/<br/>hub/models--TEN-framework--TEN_Turn_Detection"]
        Manual["Manual Directory<br/>User-specified path"]
    end
    
    subgraph "Model Loading"
        LoadFunc["AutoModelForCausalLM<br/>.from_pretrained()"]
        TokenizerFunc["AutoTokenizer<br/>.from_pretrained()"]
    end
    
    ModelHub --> Method1
    ModelHub --> Method2
    ModelHub --> Method3
    
    Method1 -->|"First run of<br/>inference.py"| Cache
    Method2 --> Manual
    Method3 --> Cache
    
    Cache --> LoadFunc
    Manual --> LoadFunc
    Cache --> TokenizerFunc
    Manual --> TokenizerFunc
    
    LoadFunc --> Model["model.cuda()<br/>Loaded on GPU"]
    TokenizerFunc --> Tokenizer["tokenizer<br/>Ready for input"]
```

Sources: [README.md:147-173](), [inference.py:33-55](), [inference.py:96-100]()

### Method 1: Automatic Download (Recommended)

The simplest method leverages HuggingFace Transformers' automatic download functionality. No manual action is required—the model downloads on first inference execution.

**How it works:**
1. Run `inference.py` with any input [inference.py:96-100]()
2. `AutoModelForCausalLM.from_pretrained()` checks local cache [inference.py:44-48]()
3. If not cached, downloads from `TEN-framework/TEN_Turn_Detection` automatically
4. Caches model in `~/.cache/huggingface/hub/` for future use
5. Subsequent runs load from local cache instantly

**Advantages:**
- Zero configuration required
- Automatic cache management
- Seamless updates when model is republished
- Works identically across all platforms

**Usage:**
```bash
# Model downloads automatically on first run
python inference.py --input "Hello world"
```

The initial download takes several minutes depending on network speed (~14GB model weights). Progress bars display download status.

Sources: [README.md:155](), [inference.py:44-48]()

### Method 2: Git LFS Clone

For users needing manual control over model location or working with version control systems that track models.

**Prerequisites:**
```bash
# Install Git LFS if not already installed
git lfs install
```

**Clone Command:**
```bash
git clone https://huggingface.co/TEN-framework/TEN_Turn_Detection
```

This creates a `TEN_Turn_Detection/` directory containing:
- Model weights (`model.safetensors` or `pytorch_model.bin`)
- Tokenizer files (`tokenizer.json`, `tokenizer_config.json`)
- Configuration (`config.json`)
- Model card (`README.md`)

**Loading from local path:**
```python
# Modify inference.py line 96 to point to local directory
model_id = './TEN_Turn_Detection'  # Instead of 'TEN-framework/TEN_Turn_Detection'
```

**Advantages:**
- Full control over model location
- No dependency on HuggingFace Hub during inference
- Suitable for air-gapped environments
- Can version control model files (with LFS)

Sources: [README.md:157-165]()

### Method 3: HuggingFace Hub Library

Programmatic download using the `huggingface_hub` Python library, useful for automation scripts or custom workflows.

**Installation:**
```bash
pip install huggingface_hub
```

**Download Script:**
```python
from huggingface_hub import snapshot_download

# Downloads to default cache directory
model_path = snapshot_download(repo_id="TEN-framework/TEN_Turn_Detection")
print(f"Model downloaded to: {model_path}")
```

**Advanced Options:**
```python
from huggingface_hub import snapshot_download

# Download to specific directory
snapshot_download(
    repo_id="TEN-framework/TEN_Turn_Detection",
    cache_dir="/path/to/custom/cache",
    local_dir="/path/to/local/model",
    local_dir_use_symlinks=False  # Copy files instead of symlinking
)
```

**Advantages:**
- Programmatic control in Python scripts
- Custom cache directories
- Fine-grained download options
- Integration with deployment pipelines

Sources: [README.md:167-173]()

---

## Model Loading Process

Understanding how the model loads into memory helps troubleshoot issues and optimize performance.

### Loading Architecture

```mermaid
flowchart TD
    LoadCall["load_model(model_id)"]
    
    LoadCall --> ModelLoad["AutoModelForCausalLM<br/>.from_pretrained(model_id)"]
    LoadCall --> TokenizerLoad["AutoTokenizer<br/>.from_pretrained(model_id)"]
    
    ModelLoad --> ModelConfig["Load config.json<br/>Model architecture"]
    ModelLoad --> ModelWeights["Load model weights<br/>~14GB safetensors/bin"]
    ModelLoad --> ModelDtype["Convert to bfloat16<br/>torch_dtype=torch.bfloat16"]
    
    TokenizerLoad --> TokenizerConfig["Load tokenizer_config.json"]
    TokenizerLoad --> VocabFiles["Load tokenizer.json<br/>Vocabulary mappings"]
    
    ModelConfig --> ModelCPU["Model initialized<br/>on CPU memory"]
    ModelWeights --> ModelCPU
    ModelDtype --> ModelCPU
    
    ModelCPU --> CUDAMove["model.cuda()<br/>Transfer to GPU"]
    
    CUDAMove --> EvalMode["model.eval()<br/>Set inference mode"]
    
    TokenizerConfig --> TokenizerReady["Tokenizer ready"]
    VocabFiles --> TokenizerReady
    
    EvalMode --> Return["Return (model, tokenizer)"]
    TokenizerReady --> Return
```

Sources: [inference.py:33-55]()

### Loading Parameters

The `load_model()` function [inference.py:33-55]() uses specific parameters for optimal performance:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `trust_remote_code` | `True` | Allows loading custom model code from HuggingFace [inference.py:46]() |
| `torch_dtype` | `torch.bfloat16` | Uses 16-bit brain floating point for memory efficiency [inference.py:47]() |
| GPU placement | `.cuda()` | Moves model to GPU for accelerated inference [inference.py:52]() |
| Evaluation mode | `.eval()` | Disables dropout and training-specific behaviors [inference.py:53]() |

### Memory Requirements

Expected memory consumption during model loading:

| Stage | CPU RAM | GPU VRAM | Notes |
|-------|---------|----------|-------|
| Initial load | ~14GB | 0GB | Model loads to CPU first |
| Transfer to GPU | ~14GB | ~7GB | bfloat16 reduces VRAM by 50% |
| Post-transfer | ~2GB | ~7GB | CPU memory released |
| During inference | ~2GB | ~8GB | Inference overhead |

Sources: [inference.py:44-53]()

---

## Environment Preparation

### GPU Configuration

TEN Turn Detection requires CUDA-capable GPU. The inference script explicitly moves the model to GPU [inference.py:52]() and expects CUDA availability.

**Verify CUDA Setup:**
```python
import torch

# Check CUDA availability
if not torch.cuda.is_available():
    print("ERROR: CUDA not available. TEN Turn Detection requires GPU.")
    exit(1)

# Check GPU memory
print(f"GPU: {torch.cuda.get_device_name(0)}")
print(f"Total VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
print(f"Available VRAM: {(torch.cuda.get_device_properties(0).total_memory - torch.cuda.memory_allocated(0)) / 1e9:.2f} GB")
```

**Common CUDA Issues:**

| Issue | Solution |
|-------|----------|
| `RuntimeError: CUDA out of memory` | Reduce batch size or close other GPU processes |
| `RuntimeError: No CUDA GPUs available` | Install CUDA toolkit and CUDA-enabled PyTorch |
| `AssertionError: Torch not compiled with CUDA` | Reinstall PyTorch with CUDA support |

### Model Loading Verification

Create a simple test script to verify model loading:

```python
#!/usr/bin/env python
# verify_setup.py

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

def verify_environment():
    print("=" * 50)
    print("TEN Turn Detection - Environment Verification")
    print("=" * 50)
    
    # Check PyTorch and CUDA
    print(f"\n✓ PyTorch version: {torch.__version__}")
    print(f"✓ CUDA available: {torch.cuda.is_available()}")
    
    if torch.cuda.is_available():
        print(f"✓ CUDA device: {torch.cuda.get_device_name(0)}")
        print(f"✓ CUDA version: {torch.version.cuda}")
    else:
        print("✗ CUDA not available - GPU required for inference")
        return False
    
    # Check transformers
    import transformers
    print(f"✓ Transformers version: {transformers.__version__}")
    
    # Attempt model loading (will download if needed)
    print("\nAttempting to load TEN_Turn_Detection model...")
    try:
        model = AutoModelForCausalLM.from_pretrained(
            "TEN-framework/TEN_Turn_Detection",
            trust_remote_code=True,
            torch_dtype=torch.bfloat16
        )
        tokenizer = AutoTokenizer.from_pretrained(
            "TEN-framework/TEN_Turn_Detection",
            trust_remote_code=True
        )
        model = model.cuda()
        model.eval()
        
        print("✓ Model loaded successfully")
        print(f"✓ Model on GPU: {next(model.parameters()).is_cuda}")
        print(f"✓ Tokenizer vocab size: {tokenizer.vocab_size}")
        
        print("\n" + "=" * 50)
        print("Environment verification PASSED")
        print("You can now run inference.py")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"\n✗ Model loading failed: {str(e)}")
        print("\nPlease check:")
        print("  1. Internet connection (for model download)")
        print("  2. Available disk space (~15GB required)")
        print("  3. GPU memory (~8GB VRAM required)")
        return False

if __name__ == "__main__":
    verify_environment()
```

Run this script after installation to confirm your environment is properly configured:

```bash
python verify_setup.py
```

Sources: [inference.py:33-55](), [inference.py:96-100]()

---

## Cache Management

HuggingFace Transformers caches downloaded models in a centralized location to avoid redundant downloads.

### Cache Location

| Platform | Default Cache Directory |
|----------|------------------------|
| Linux | `~/.cache/huggingface/hub/` |
| macOS | `~/.cache/huggingface/hub/` |
| Windows | `%USERPROFILE%\.cache\huggingface\hub\` |

### Cache Structure

```
~/.cache/huggingface/hub/
└── models--TEN-framework--TEN_Turn_Detection/
    ├── blobs/
    │   ├── [sha256 hashes of model files]
    │   └── ...
    ├── refs/
    │   └── main
    └── snapshots/
        └── [commit hash]/
            ├── config.json
            ├── model.safetensors
            ├── tokenizer.json
            └── ...
```

### Custom Cache Directory

Set the `HF_HOME` environment variable to use a custom cache location:

```bash
# Linux/macOS
export HF_HOME=/path/to/custom/cache

# Windows
set HF_HOME=C:\path\to\custom\cache

# Then run inference
python inference.py --input "test"
```

### Cache Cleanup

To free disk space, remove cached models:

```bash
# Remove specific model
rm -rf ~/.cache/huggingface/hub/models--TEN-framework--TEN_Turn_Detection

# Clear entire HuggingFace cache
rm -rf ~/.cache/huggingface/hub/
```

The model will re-download on next inference execution.

Sources: [README.md:155]()

---

## Troubleshooting

### Common Installation Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| `ImportError: No module named 'transformers'` | Package not installed | Run `pip install transformers>=4.45.0` |
| `ImportError: No module named 'torch'` | PyTorch not installed | Run `pip install torch>=2.0.0` |
| `RuntimeError: CUDA out of memory` | Insufficient GPU memory | Close other GPU processes or use GPU with more VRAM |
| `RuntimeError: No CUDA GPUs available` | CUDA not installed or torch CPU-only | Install CUDA toolkit and CUDA-enabled PyTorch |
| `OSError: [Errno 28] No space left on device` | Insufficient disk space | Free up ~15GB for model weights |
| `HTTPError: 401 Client Error` | HuggingFace authentication issue (unlikely for public models) | Check network connectivity |
| Model download stalls | Network interruption | Restart download; cache will resume where it left off |

### Verification Steps

After installation, verify each component:

1. **Python Version:**
   ```bash
   python --version  # Should be 3.8+
   ```

2. **Package Installation:**
   ```bash
   pip list | grep transformers  # Should show >=4.45.0
   pip list | grep torch          # Should show >=2.0.0
   ```

3. **CUDA Availability:**
   ```bash
   python -c "import torch; print(torch.cuda.is_available())"  # Should print True
   ```

4. **Model Accessibility:**
   ```bash
   python -c "from transformers import AutoModelForCausalLM; print('OK')"
   ```

If all steps pass, proceed to the [Quick Start Guide](#3.1) for your first inference.

Sources: [README.md:139-145](), [inference.py:11-12](), [inference.py:44-52]()

---

## Next Steps

With the environment configured and model acquired, you are ready to run inference:

- **Quick Start Guide (#3.1)**: Step-by-step walkthrough for running your first classification
- **Implementation Reference (#6)**: Detailed API documentation for `inference.py`
- **Model Details (#4)**: Deep dive into model architecture and capabilities
- **Turn Classification System (#5)**: Understanding the three-state classification logic

---

