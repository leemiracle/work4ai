# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/noisereduce.png](assets/noisereduce.png)
- [noisereduce.png](noisereduce.png)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides an overview of the **noisereduce** library, a Python package for noise reduction in time-domain audio signals using spectral gating techniques. The library implements algorithms for reducing noise in speech, bioacoustics, and physiological signals through frequency-domain masking operations.

For detailed API usage patterns, see [Core API Reference](#3.1). For algorithm implementation details, see [Algorithm Reference](#4). For PyTorch-specific functionality, see [PyTorch Integration](#3.3).

Sources: [README.md:13-14](), [setup.py:10]()

## Core Concepts and Algorithms

Noisereduce employs **spectral gating**, a form of noise gate that operates in the frequency domain. The system computes a spectrogram of the input signal, estimates noise thresholds for each frequency band, and applies a mask to gate frequencies below the threshold.

The library provides three distinct algorithm implementations:

| Algorithm Type | Characteristics | Use Case |
|----------------|----------------|----------|
| **Stationary** | Fixed noise threshold across entire signal | Consistent background noise |
| **Non-stationary** | Adaptive threshold that updates over time | Time-varying noise characteristics |
| **PyTorch** | GPU-accelerated with neural network integration | High-performance processing |

**Stationary Algorithm Process**:
1. Calculate spectrogram over noise clip
2. Compute statistics over noise spectrogram  
3. Determine threshold based on noise statistics
4. Apply mask to signal spectrogram with smoothing

**Non-stationary Algorithm Process**:
1. Calculate signal spectrogram
2. Apply time-smoothed IIR filtering per frequency channel
3. Generate adaptive mask from smoothed spectrogram
4. Apply frequency and time smoothing to mask

Sources: [README.md:13-47](), [README.md:49-59]()

## System Architecture

### Main API Entry Points

The system provides dual API interfaces for different usage patterns:

```mermaid
graph TB
    subgraph "Primary APIs"
        reduce_noise["reduce_noise()"]
        TorchGate["TorchGate"]
    end
    
    subgraph "Algorithm Backends"
        stationary["SpectralGateStationary"]
        nonstationary["SpectralGateNonStationary"] 
        torch_impl["StreamedTorchGate"]
    end
    
    subgraph "Core Parameters"
        use_torch["use_torch"]
        stationary_param["stationary"]
        sr["sr"]
        y["y"]
    end
    
    reduce_noise --> stationary
    reduce_noise --> nonstationary
    reduce_noise --> torch_impl
    TorchGate --> torch_impl
    
    use_torch --> torch_impl
    stationary_param --> stationary
    stationary_param --> nonstationary
    sr --> reduce_noise
    y --> reduce_noise
```

Sources: [README.md:68-78](), [README.md:149-163]()

### Processing Pipeline Architecture

```mermaid
flowchart LR
    subgraph "Input"
        audio_signal["y (audio signal)"]
        sample_rate["sr (sample rate)"]
        noise_signal["y_noise (optional)"]
        params["Algorithm Parameters"]
    end
    
    subgraph "Algorithm Selection"
        api_entry["reduce_noise()"]
        backend_select{"Backend Selection"}
        torch_check{"use_torch=True?"}
        stationary_check{"stationary=True?"}
    end
    
    subgraph "Processing Engines"
        spectral_stationary["SpectralGateStationary"]
        spectral_nonstationary["SpectralGateNonStationary"]
        torch_gate["StreamedTorchGate"]
    end
    
    subgraph "Signal Processing Steps"
        stft["STFT Computation"]
        mask_gen["Mask Generation"]
        mask_smooth["Mask Smoothing"]
        istft["Inverse STFT"]
    end
    
    subgraph "Output"
        clean_audio["Denoised Audio"]
    end
    
    audio_signal --> api_entry
    sample_rate --> api_entry
    noise_signal --> api_entry
    params --> api_entry
    
    api_entry --> backend_select
    backend_select --> torch_check
    torch_check -->|Yes| torch_gate
    torch_check -->|No| stationary_check
    stationary_check -->|Yes| spectral_stationary
    stationary_check -->|No| spectral_nonstationary
    
    spectral_stationary --> stft
    spectral_nonstationary --> stft
    torch_gate --> stft
    
    stft --> mask_gen
    mask_gen --> mask_smooth
    mask_smooth --> istft
    istft --> clean_audio
```

Sources: [README.md:82-147](), [README.md:164-178]()

## Algorithm Implementation Types

The system implements three core processing approaches, each with distinct computational characteristics:

### Traditional Python Implementation

```mermaid
graph TB
    subgraph "Stationary Processing"
        stat_noise["Noise Profile Estimation"]
        stat_thresh["Static Threshold Calculation"]
        stat_mask["Statistical Masking"]
    end
    
    subgraph "Non-stationary Processing"  
        nonstat_smooth["Time-smoothed Spectrogram"]
        nonstat_adapt["Adaptive Threshold"]
        nonstat_sigmoid["Sigmoid Masking"]
    end
    
    subgraph "Common Operations"
        freq_smooth["freq_mask_smooth_hz"]
        time_smooth["time_mask_smooth_ms"]
        n_fft["n_fft"]
        hop_length["hop_length"]
    end
    
    stat_noise --> stat_thresh
    stat_thresh --> stat_mask
    nonstat_smooth --> nonstat_adapt
    nonstat_adapt --> nonstat_sigmoid
    
    stat_mask --> freq_smooth
    nonstat_sigmoid --> freq_smooth
    freq_smooth --> time_smooth
```

### PyTorch Implementation

```mermaid
graph TB
    subgraph "TorchGate Module"
        tg_init["TorchGate.__init__()"]
        tg_forward["TorchGate.forward()"]
        device_mgmt["Device Management"]
    end
    
    subgraph "GPU Operations"
        torch_stft["Torch STFT"]
        tensor_ops["Tensor Operations"]
        batch_process["Batch Processing"]
    end
    
    subgraph "Neural Network Integration"
        nn_module["nn.Module"]
        grad_support["Gradient Support"]
        backprop["Backpropagation"]
    end
    
    tg_init --> device_mgmt
    tg_forward --> torch_stft
    torch_stft --> tensor_ops
    tensor_ops --> batch_process
    
    nn_module --> tg_init
    grad_support --> tg_forward
    backprop --> grad_support
```

Sources: [README.md:20-23](), [README.md:149-178]()

## Key Configuration Parameters

The system exposes extensive configuration through the `reduce_noise` function parameters:

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| **Core** | `y`, `sr`, `y_noise` | Input signal and sample rate |
| **Algorithm** | `stationary`, `use_torch` | Algorithm selection |
| **Thresholding** | `n_std_thresh_stationary`, `prop_decrease` | Noise threshold control |
| **Processing** | `n_fft`, `hop_length`, `win_length` | STFT parameters |
| **Smoothing** | `freq_mask_smooth_hz`, `time_mask_smooth_ms` | Mask smoothing |
| **Performance** | `chunk_size`, `n_jobs`, `device` | Processing optimization |

The PyTorch `TorchGate` module provides equivalent parameters with PyTorch-native tensor handling and GPU acceleration support.

Sources: [README.md:82-147](), [README.md:164-178]()

## Package Structure and Dependencies

The system maintains a modular architecture with clear separation between core algorithms, utilities, and optional PyTorch functionality:

```mermaid
graph TB
    subgraph "Core Dependencies"
        scipy["scipy"]
        numpy["numpy"] 
        matplotlib["matplotlib"]
        tqdm["tqdm"]
        joblib["joblib"]
    end
    
    subgraph "Optional Dependencies"
        pytorch["torch>=1.9.0"]
    end
    
    subgraph "Main Package"
        noisereduce["noisereduce"]
    end
    
    subgraph "Entry Points"
        reduce_noise_func["reduce_noise()"]
        torchgate_mod["torchgate.TorchGate"]
    end
    
    scipy --> noisereduce
    numpy --> noisereduce
    matplotlib --> noisereduce
    tqdm --> noisereduce
    joblib --> noisereduce
    
    pytorch --> torchgate_mod
    noisereduce --> reduce_noise_func
    noisereduce --> torchgate_mod
```

Sources: [setup.py:24-28](), [README.md:61-62]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environment.yml](environment.yml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive guidance for installing the noisereduce library and setting up your development environment. It covers basic user installation, development setup, optional dependencies, and environment configuration. For usage instructions after installation, see [User Guide](#3). For development workflows and contribution guidelines, see [Development Guide](#6).

## Installation Methods Overview

The noisereduce package supports multiple installation approaches depending on your use case and requirements. The installation process is managed through standard Python packaging tools with dependencies defined in the package configuration.

### Installation Flow Diagram

```mermaid
flowchart TD
    USER["User Installation Need"] --> METHOD{Installation Method}
    
    METHOD -->|End User| PIP["pip install noisereduce"]
    METHOD -->|Development| DEV["Development Installation"]
    METHOD -->|Conda Environment| CONDA["Conda Setup"]
    
    PIP --> CORE["Core Dependencies Installation"]
    DEV --> EDITABLE["pip install -e ."]
    CONDA --> ENV_FILE["environment.yml"]
    
    CORE --> OPTIONAL{Optional Dependencies}
    EDITABLE --> DEV_DEPS["Development Dependencies"]
    ENV_FILE --> CONDA_DEPS["Conda Dependencies"]
    
    OPTIONAL -->|PyTorch Features| TORCH["pip install noisereduce[PyTorch]"]
    OPTIONAL -->|Standard Only| COMPLETE["Installation Complete"]
    
    DEV_DEPS --> TEST_DEPS["pytest, coverage, etc."]
    TORCH --> GPU_SUPPORT["GPU Acceleration Available"]
    CONDA_DEPS --> NOTEBOOK["Jupyter Notebook Ready"]
    
    TEST_DEPS --> DEV_COMPLETE["Development Environment Ready"]
    GPU_SUPPORT --> COMPLETE
    NOTEBOOK --> COMPLETE
    DEV_COMPLETE --> COMPLETE
```

Sources: [setup.py:1-28](), [environment.yml:1-14](), [requirements.txt:1-17]()

## Basic Installation

### Standard Installation

Install noisereduce from PyPI using pip:

```bash
pip install noisereduce
```

This installs the core package with essential dependencies as specified in the package configuration.

### Installation with PyTorch Support

For GPU acceleration and neural network integration capabilities, install with PyTorch support:

```bash
pip install noisereduce[PyTorch]
```

This includes the optional PyTorch dependency with version constraints for compatibility.

Sources: [setup.py:25-27]()

## Development Installation

### Local Development Setup

For contributing to the project or modifying the source code, install in editable mode:

```bash
git clone https://github.com/timsainb/noisereduce.git
cd noisereduce
pip install -e .
```

### Development Dependencies

Install additional development and testing dependencies:

```bash
pip install -r requirements.txt
```

This includes testing frameworks, coverage tools, and development utilities.

Sources: [requirements.txt:12-17]()

## Conda Environment Setup

### Creating the Environment

Use the provided conda environment file for a complete development setup:

```bash
conda env create -f environment.yml
conda activate noisereduce
```

The conda environment includes Python 3.6 and Jupyter notebook support for interactive development.

### Environment Configuration

The conda environment specification includes:
- Python 3.6 runtime
- Jupyter notebook with version constraints
- Core scientific computing packages
- Package installation via pip

Sources: [environment.yml:1-14]()

## Dependencies Architecture

### Core Dependencies Structure

```mermaid
graph TB
    subgraph "noisereduce Package"
        MAIN["noisereduce"]
    end
    
    subgraph "Core Dependencies"
        SCIPY["scipy"]
        MATPLOTLIB["matplotlib"]  
        NUMPY["numpy"]
        TQDM["tqdm"]
        JOBLIB["joblib"]
    end
    
    subgraph "Optional Dependencies"
        TORCH["torch>=1.9.0"]
    end
    
    subgraph "Development Dependencies"
        PYTEST["pytest>=3.6"]
        COVERAGE["coverage"]
        PYTEST_COV["pytest-cov"]
        PYTEST_ORDER["pytest-ordering"]
        COVERALLS["python-coveralls"]
    end
    
    MAIN --> SCIPY
    MAIN --> MATPLOTLIB
    MAIN --> NUMPY
    MAIN --> TQDM
    MAIN --> JOBLIB
    
    MAIN -.->|extras_require| TORCH
    
    MAIN -.->|development| PYTEST
    MAIN -.->|development| COVERAGE
    MAIN -.->|development| PYTEST_COV
    MAIN -.->|development| PYTEST_ORDER
    MAIN -.->|development| COVERALLS
```

Sources: [setup.py:24](), [setup.py:25-27](), [requirements.txt:12-17]()

### Dependency Specifications

| Dependency | Purpose | Version Constraint | Required |
|------------|---------|-------------------|----------|
| `scipy` | Scientific computing, signal processing | Latest | Yes |
| `matplotlib` | Plotting and visualization | Latest | Yes |
| `numpy` | Numerical arrays and operations | Latest | Yes |
| `tqdm` | Progress bars for processing | Latest | Yes |
| `joblib` | Parallel processing utilities | Latest | Yes |
| `torch` | PyTorch for GPU acceleration | >=1.9.0 | Optional |

Sources: [setup.py:24](), [setup.py:26]()

## Installation Verification

### Testing Basic Installation

Verify the installation by importing the main module:

```python
import noisereduce as nr
print(nr.__version__)
```

### Testing PyTorch Integration

If PyTorch was installed, verify the optional components:

```python
import noisereduce as nr
# Test TorchGate availability
try:
    from noisereduce.torchgate import TorchGate
    print("PyTorch integration available")
except ImportError:
    print("PyTorch not available")
```

### Running Tests

For development installations, run the test suite to verify everything works correctly:

```bash
pytest tests/
```

Sources: [requirements.txt:14]()

## Package Configuration Details

### Setup Configuration

The package is configured with standard Python packaging metadata including:
- Package name: `noisereduce`
- Version: `3.0.3`
- License: MIT
- Python 3 compatibility
- Scientific/research classification

### Distribution Settings

The package supports:
- Automatic package discovery via `find_packages()`
- Long description from README.md
- Markdown content type for package description
- PyPI classification for discoverability

Sources: [setup.py:6-23]()

## Troubleshooting Installation

### Common Issues

1. **Missing dependencies**: Ensure pip is up to date before installation
2. **PyTorch compatibility**: Verify CUDA version compatibility if using GPU features
3. **Python version**: The conda environment specifies Python 3.6, but the package supports Python 3 generally
4. **Development tools**: Some development dependencies may require additional system libraries

### Environment Conflicts

When using conda environments, activate the correct environment before installation to avoid conflicts with system packages or other environments.

Sources: [environment.yml:6](), [setup.py:17-19]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [noisereduce/noisereduce.py](noisereduce/noisereduce.py)

</details>



This document provides a comprehensive guide to using the noisereduce library for audio noise reduction. It covers the main API entry points, basic usage patterns, parameter selection, and common workflows. For detailed API documentation, see [Core API Reference](#3.1). For algorithm-specific guidance, see [Algorithm Selection Guide](#3.2). For PyTorch-specific features, see [PyTorch Integration](#3.3).

## API Entry Points and Workflow

The noisereduce library provides two primary interfaces for noise reduction: the unified `reduce_noise` function and the PyTorch-native `TorchGate` module. The following diagram shows how these entry points map to the underlying processing engines:

**API Entry Points and Processing Flow**
```mermaid
flowchart TD
    USER["User Audio Input"] --> ENTRY{"`API Selection`"}
    
    ENTRY -->|"Standard Python"| REDUCE_NOISE["reduce_noise()"]
    ENTRY -->|"PyTorch Integration"| TORCH_GATE["TorchGate()"]
    
    REDUCE_NOISE --> BACKEND{"`use_torch Parameter`"}
    BACKEND -->|"use_torch=False"| CLASSIC{"`stationary Parameter`"}
    BACKEND -->|"use_torch=True"| STREAMED_TORCH["StreamedTorchGate"]
    
    CLASSIC -->|"stationary=True"| SPECTRAL_STAT["SpectralGateStationary"]
    CLASSIC -->|"stationary=False"| SPECTRAL_NON["SpectralGateNonStationary"]
    
    TORCH_GATE --> TORCH_CORE["TorchGate Core"]
    STREAMED_TORCH --> TORCH_CORE
    
    SPECTRAL_STAT --> OUTPUT["Enhanced Audio"]
    SPECTRAL_NON --> OUTPUT
    TORCH_CORE --> OUTPUT
```

Sources: [noisereduce/noisereduce.py:13-185](), [README.md:68-147]()

## Basic Usage Patterns

### Standard Noise Reduction

The simplest usage requires only the audio signal and sample rate. The library automatically selects appropriate parameters for most common scenarios:

```python
import noisereduce as nr
reduced_noise = nr.reduce_noise(y=audio_data, sr=sample_rate)
```

### Stationary vs Non-Stationary Selection

The algorithm selection depends on the nature of your noise characteristics:

| Algorithm Type | Parameter Setting | Use Case |
|----------------|-------------------|----------|
| Non-stationary (default) | `stationary=False` | Dynamic noise environments, varying background |
| Stationary | `stationary=True` | Constant noise sources, HVAC, electronic hum |

Sources: [noisereduce/noisereduce.py:48-49](), [README.md:16-18]()

### PyTorch Interface

For GPU acceleration or neural network integration:

```python
from noisereduce.torchgate import TorchGate as TG
tg = TG(sr=sample_rate, nonstationary=True).to(device)
enhanced_audio = tg(noisy_audio_tensor)
```

Sources: [README.md:152-162]()

## Core Parameters and Configuration

The following table summarizes the key parameters for controlling noise reduction behavior:

**Essential Parameters**

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `y` | np.ndarray | Required | Input audio signal |
| `sr` | int | Required | Sample rate |
| `stationary` | bool | False | Algorithm selection |
| `prop_decrease` | float | 1.0 | Noise reduction strength (0.0-1.0) |
| `y_noise` | np.ndarray | None | Dedicated noise sample (stationary only) |

**Algorithm-Specific Parameters**

| Parameter | Algorithm | Default | Purpose |
|-----------|-----------|---------|---------|
| `n_std_thresh_stationary` | Stationary | 1.5 | Threshold sensitivity |
| `time_constant_s` | Non-stationary | 2.0 | Noise floor estimation window |
| `thresh_n_mult_nonstationary` | Non-stationary | 2 | Threshold multiplier |
| `sigmoid_slope_nonstationary` | Non-stationary | 10 | Mask smoothness |

Sources: [noisereduce/noisereduce.py:40-108](), [README.md:81-147]()

## Processing Architecture and Data Flow

The following diagram illustrates how audio data flows through the noisereduce processing pipeline:

**Processing Pipeline Data Flow**
```mermaid
flowchart LR
    subgraph INPUT["Input Stage"]
        AUDIO_IN["y: Audio Signal"]
        SR["sr: Sample Rate"]
        NOISE_IN["y_noise: Noise Sample"]
        PARAMS["Processing Parameters"]
    end
    
    subgraph CHUNKING["Chunking Layer"]
        CHUNK_SIZE["chunk_size"]
        PADDING["padding"]
        N_JOBS["n_jobs: Parallel Processing"]
    end
    
    subgraph SPECTRAL["Spectral Analysis"]
        N_FFT["n_fft"]
        WIN_LENGTH["win_length"]
        HOP_LENGTH["hop_length"]
        STFT["STFT Computation"]
    end
    
    subgraph MASKING["Mask Generation"]
        FREQ_SMOOTH["freq_mask_smooth_hz"]
        TIME_SMOOTH["time_mask_smooth_ms"]
        MASK_CALC["Mask Calculation"]
    end
    
    subgraph OUTPUT_STAGE["Output Stage"]
        ISTFT["Inverse STFT"]
        AUDIO_OUT["Enhanced Audio"]
    end
    
    AUDIO_IN --> CHUNKING
    SR --> SPECTRAL
    NOISE_IN --> MASKING
    PARAMS --> MASKING
    
    CHUNKING --> SPECTRAL
    SPECTRAL --> STFT
    STFT --> MASKING
    
    MASKING --> MASK_CALC
    MASK_CALC --> ISTFT
    ISTFT --> AUDIO_OUT
```

Sources: [noisereduce/noisereduce.py:69-99](), [README.md:117-141]()

## Performance Configuration

### Memory and Compute Trade-offs

| Parameter | Impact | Recommendation |
|-----------|--------|----------------|
| `chunk_size` | Memory usage vs. processing time | 60000 (default) for balanced performance |
| `padding` | Artifact reduction vs. memory | 30000 (default), increase for longer time constants |
| `n_jobs` | CPU utilization | -1 for all cores, 1 for single-threaded |
| `use_torch` | GPU acceleration | True for large datasets or real-time processing |

### STFT Configuration

The Short-Time Fourier Transform parameters control the time-frequency trade-off:

| Parameter | Audio Type | Recommended Value |
|-----------|------------|-------------------|
| `n_fft` | Music | 2048 |
| `n_fft` | Speech | 512 |
| `n_fft` | General | 1024 (default) |

Sources: [noisereduce/noisereduce.py:76-84](), [README.md:117-125]()

## Device and Backend Selection

### PyTorch Backend Configuration

When using `use_torch=True` or the `TorchGate` interface directly:

| Configuration | Parameter | Usage |
|---------------|-----------|-------|
| GPU Processing | `device="cuda"` | Default for GPU acceleration |
| CPU Processing | `device="cpu"` | Fallback or explicit CPU usage |
| Auto Detection | `torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")` | Recommended pattern |

### Backend Compatibility

| Feature | Standard Backend | PyTorch Backend |
|---------|------------------|-----------------|
| Parallel Processing | ✓ (`n_jobs > 1`) | ✗ (single job only) |
| GPU Acceleration | ✗ | ✓ |
| Neural Network Integration | ✗ | ✓ |
| Memory Efficiency | Moderate | High |

Sources: [noisereduce/noisereduce.py:110-118](), [noisereduce/noisereduce.py:34-35](), [README.md:143-146]()

## Error Handling and Validation

### Common Error Scenarios

| Error Type | Cause | Solution |
|------------|-------|----------|
| `ImportError` | PyTorch not installed when `use_torch=True` | Install PyTorch or use standard backend |
| `ValueError` | `n_jobs != 1` with `use_torch=True` | Set `n_jobs=1` for PyTorch backend |
| Memory errors | Large `chunk_size` with limited RAM | Reduce `chunk_size` parameter |
| Shape mismatches | Incompatible audio dimensions | Ensure proper array shapes and dimensions |

### Input Validation

The library expects specific input formats:

- Audio signal `y`: 1D or 2D numpy array (channels × samples)
- Sample rate `sr`: Positive integer
- Noise signal `y_noise`: Same format as `y` (for stationary algorithm)

Sources: [noisereduce/noisereduce.py:110-118]()

## Common Usage Workflows

### Workflow 1: Quick Audio Enhancement
For immediate noise reduction with minimal configuration:
1. Load audio with appropriate library (scipy.io.wavfile, librosa, etc.)
2. Call `reduce_noise(y=audio, sr=sample_rate)`
3. Save or process the enhanced audio

### Workflow 2: Optimized Processing
For performance-critical applications:
1. Determine appropriate algorithm (`stationary` vs non-stationary)
2. Configure STFT parameters based on audio characteristics
3. Set parallel processing (`n_jobs`) or GPU acceleration (`use_torch`)
4. Process audio with optimized parameters

### Workflow 3: Custom Noise Profile
For stationary noise with known characteristics:
1. Extract noise-only sample from recording
2. Use `reduce_noise(y=audio, sr=sample_rate, y_noise=noise_sample, stationary=True)`
3. Adjust `prop_decrease` and `n_std_thresh_stationary` as needed

Sources: [README.md:70-79](), [README.md:32-47]()

---

# Page: Core API Reference

# Core API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [noisereduce/noisereduce.py](noisereduce/noisereduce.py)

</details>



This page documents the primary entry point for noisereduce: the `reduce_noise` function. This function provides a unified interface for all noise reduction algorithms, handling parameter validation, algorithm selection, and processing orchestration. For algorithm-specific details, see [Algorithm Reference](#4). For PyTorch-specific usage patterns, see [PyTorch Integration](#3.3).

## Function Overview

The `reduce_noise` function serves as the main API gateway, routing requests to appropriate processing engines based on user parameters. It supports three distinct processing paths: stationary noise reduction, non-stationary noise reduction, and PyTorch-accelerated processing.

```mermaid
flowchart TB
    USER["reduce_noise()"] --> TORCH_CHECK{"use_torch=True?"}
    
    TORCH_CHECK -->|Yes| TORCH_VALIDATE["Validate PyTorch availability<br/>Check n_jobs=1 constraint"]
    TORCH_CHECK -->|No| CLASSIC_ROUTE{"stationary=True?"}
    
    TORCH_VALIDATE --> TORCH_ENGINE["StreamedTorchGate"]
    
    CLASSIC_ROUTE -->|Yes| STAT_ENGINE["SpectralGateStationary"]
    CLASSIC_ROUTE -->|No| NONSTAT_ENGINE["SpectralGateNonStationary"]
    
    TORCH_ENGINE --> RESULT["get_traces()"]
    STAT_ENGINE --> RESULT
    NONSTAT_ENGINE --> RESULT
    
    RESULT --> OUTPUT["Enhanced Audio Array"]
```

Sources: [noisereduce/noisereduce.py:13-185]()

## Function Signature

The `reduce_noise` function accepts a comprehensive set of parameters controlling all aspects of the noise reduction process:

```python
reduce_noise(
    y, sr, stationary=False, y_noise=None, prop_decrease=1.0,
    time_constant_s=2.0, freq_mask_smooth_hz=500, time_mask_smooth_ms=50,
    thresh_n_mult_nonstationary=2, sigmoid_slope_nonstationary=10,
    n_std_thresh_stationary=1.5, tmp_folder=None, chunk_size=600000,
    padding=30000, n_fft=1024, win_length=None, hop_length=None,
    clip_noise_stationary=True, use_tqdm=False, n_jobs=1,
    use_torch=False, device="cuda"
)
```

Sources: [noisereduce/noisereduce.py:13-36]()

## Core Parameters

### Input Signal Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `y` | `np.ndarray` | Input signal, shape `(frames,)` or `(channels, frames)` | Required |
| `sr` | `int` | Sample rate of input signal | Required |
| `y_noise` | `np.ndarray` | Optional noise sample for stationary algorithm | `None` |

### Algorithm Selection

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `stationary` | `bool` | Use stationary vs non-stationary algorithm | `False` |
| `use_torch` | `bool` | Enable PyTorch-accelerated processing | `False` |
| `device` | `str` | PyTorch device specification | `"cuda"` |

Sources: [noisereduce/noisereduce.py:42-48]()

### Processing Control Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `prop_decrease` | `float` | Noise reduction proportion (0.0-1.0) | `1.0` |
| `chunk_size` | `int` | Signal chunk size for processing | `600000` |
| `padding` | `int` | Chunk padding for overlap processing | `30000` |
| `n_jobs` | `int` | Parallel processing jobs (-1 for all cores) | `1` |
| `tmp_folder` | `str` | Temporary directory for parallel processing | `None` |
| `use_tqdm` | `bool` | Display progress bars | `False` |

Sources: [noisereduce/noisereduce.py:50-76](), [noisereduce/noisereduce.py:100-107]()

## STFT Configuration Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `n_fft` | `int` | FFT window size (power of 2 recommended) | `1024` |
| `win_length` | `int` | Window length for STFT | `None` (uses `n_fft`) |
| `hop_length` | `int` | Samples between STFT columns | `None` (uses `win_length // 4`) |

Sources: [noisereduce/noisereduce.py:76-99]()

## Algorithm-Specific Parameters

### Stationary Algorithm

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `n_std_thresh_stationary` | `float` | Standard deviations above noise mean for threshold | `1.5` |
| `clip_noise_stationary` | `bool` | Clip noise estimates to reasonable bounds | `True` |

### Non-Stationary Algorithm

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `time_constant_s` | `float` | Time constant for noise floor computation (seconds) | `2.0` |
| `thresh_n_mult_nonstationary` | `int` | Threshold multiplier for non-stationary processing | `2` |
| `sigmoid_slope_nonstationary` | `int` | Sigmoid slope for smooth masking | `10` |

### Mask Smoothing

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `freq_mask_smooth_hz` | `int` | Frequency smoothing range (Hz) | `500` |
| `time_mask_smooth_ms` | `int` | Time smoothing range (milliseconds) | `50` |

Sources: [noisereduce/noisereduce.py:54-65]()

## Processing Engine Routing

The function routes processing based on parameter configuration, with specific validation rules for each path:

```mermaid
flowchart TD
    START["reduce_noise() called"] --> TORCH_CHECK{"use_torch == True?"}
    
    TORCH_CHECK -->|Yes| TORCH_AVAIL{"TORCH_AVAILABLE?"}
    TORCH_AVAIL -->|No| ERROR1["ImportError:<br/>Torch not installed"]
    TORCH_AVAIL -->|Yes| JOBS_CHECK{"n_jobs == 1?"}
    JOBS_CHECK -->|No| ERROR2["ValueError:<br/>n_jobs must be 1 with torch"]
    JOBS_CHECK -->|Yes| TORCH_GATE["StreamedTorchGate<br/>initialization"]
    
    TORCH_CHECK -->|No| STAT_CHECK{"stationary == True?"}
    STAT_CHECK -->|Yes| STAT_GATE["SpectralGateStationary<br/>initialization"]
    STAT_CHECK -->|No| NONSTAT_GATE["SpectralGateNonStationary<br/>initialization"]
    
    TORCH_GATE --> PROCESS["sg.get_traces()"]
    STAT_GATE --> PROCESS
    NONSTAT_GATE --> PROCESS
    
    PROCESS --> RETURN["Return enhanced audio"]
```

Sources: [noisereduce/noisereduce.py:110-185]()

## Chunking and Parallel Processing

The `reduce_noise` function supports automatic chunking for large audio files and parallel processing across multiple CPU cores. This functionality is implemented within the individual processing engines.

### Chunking Strategy

```mermaid
flowchart LR
    AUDIO["Large Audio Signal"] --> CHUNKS["Split into chunks<br/>size=chunk_size"]
    CHUNKS --> PAD["Add padding<br/>size=padding"]
    PAD --> PARALLEL["Process chunks<br/>in parallel<br/>n_jobs workers"]
    PARALLEL --> MERGE["Merge results<br/>handle overlaps"]
    MERGE --> OUTPUT["Final enhanced audio"]
```

### Chunking Parameters

- **`chunk_size`**: Controls memory usage vs processing speed tradeoff
  - Larger values: Higher memory usage, potentially faster processing
  - Smaller values: Lower memory usage, potentially slower processing
  - Default: `600000` samples

- **`padding`**: Ensures continuity across chunk boundaries
  - Must be sufficient for the chosen `time_constant_s`
  - Default: `30000` samples

- **`n_jobs`**: Controls parallel processing
  - `1`: Sequential processing
  - `>1`: Specific number of parallel workers
  - `-1`: Use all available CPU cores
  - **Constraint**: Must be `1` when `use_torch=True`

Sources: [noisereduce/noisereduce.py:69-75](), [noisereduce/noisereduce.py:102-103](), [noisereduce/noisereduce.py:115-118]()

## Engine Parameter Mapping

Each processing engine receives a subset of the total parameters based on its capabilities:

| Parameter Group | Stationary | Non-Stationary | PyTorch |
|-----------------|------------|----------------|---------|
| Core Input | ✓ | ✓ | ✓ |
| STFT Config | ✓ | ✓ | ✓ |
| Chunking | ✓ | ✓ | ✓ |
| Stationary-specific | ✓ | ✗ | ✓ |
| Non-stationary-specific | ✗ | ✓ | ✓ |
| PyTorch-specific | ✗ | ✗ | ✓ |

Sources: [noisereduce/noisereduce.py:146-164](), [noisereduce/noisereduce.py:167-184](), [noisereduce/noisereduce.py:122-143]()

## Return Value

The function returns a NumPy array containing the enhanced audio signal:

- **Type**: `np.ndarray`
- **Shape**: Same as input signal `y`
- **Data Type**: Same as input signal (typically `float32` or `float64`)
- **Range**: Amplitude values in the same range as input

The processed signal maintains the same sample rate and channel configuration as the input, with noise components reduced according to the specified parameters.

Sources: [noisereduce/noisereduce.py:185]()

---

# Page: Algorithm Selection Guide

# Algorithm Selection Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/stationary-vs-nonstationary.jpg](assets/stationary-vs-nonstationary.jpg)
- [noisereduce/spectralgate/__init__.py](noisereduce/spectralgate/__init__.py)

</details>



## Purpose and Scope

This guide helps you choose the appropriate noise reduction algorithm for your specific use case. The noisereduce library provides three distinct processing engines, each optimized for different noise characteristics and computational requirements. This document covers algorithm selection criteria, parameter considerations, and implementation mapping.

For detailed API usage, see [Core API Reference](#3.1). For PyTorch-specific integration patterns, see [PyTorch Integration](#3.3). For deep technical details about each algorithm, see [Algorithm Reference](#4).

## Algorithm Overview

The noisereduce library implements three core algorithms accessible through different entry points:

| Algorithm | Class | Entry Point | Primary Use Case |
|-----------|-------|-------------|------------------|
| Stationary | `SpectralGateStationary` | `reduce_noise(stationary=True)` | Consistent background noise |
| Non-stationary | `SpectralGateNonStationary` | `reduce_noise(stationary=False)` | Time-varying noise patterns |
| PyTorch | `StreamedTorchGate` | `reduce_noise(use_torch=True)` or `TorchGate` | GPU acceleration, neural networks |

## Decision Framework

### Algorithm Selection Flowchart

```mermaid
flowchart TD
    START["Audio Signal + Requirements"] --> TORCH_NEED{"Need GPU acceleration or<br/>neural network integration?"}
    
    TORCH_NEED -->|Yes| TORCH_CHOICE{"Standalone processing<br/>or part of larger network?"}
    TORCH_CHOICE -->|Standalone| TORCH_REDUCE["reduce_noise(use_torch=True)"]
    TORCH_CHOICE -->|Neural Network| TORCH_MODULE["TorchGate nn.Module"]
    
    TORCH_NEED -->|No| NOISE_TYPE{"What type of noise<br/>are you dealing with?"}
    
    NOISE_TYPE -->|"Consistent background noise<br/>(fan, hum, static)"| STATIONARY_IMPL["SpectralGateStationary<br/>reduce_noise(stationary=True)"]
    
    NOISE_TYPE -->|"Time-varying noise<br/>(traffic, crowd, wind)"| NONSTAT_IMPL["SpectralGateNonStationary<br/>reduce_noise(stationary=False)"]
    
    NOISE_TYPE -->|"Unknown/Mixed"| DURATION{"Signal duration and<br/>computational constraints?"}
    
    DURATION -->|"Short signals<br/>< 10 seconds"| TRY_BOTH["Try both algorithms<br/>compare results"]
    DURATION -->|"Long signals<br/>or real-time"| DEFAULT_NONSTAT["Default: Non-stationary<br/>More adaptive"]
    
    style TORCH_REDUCE fill:#f9f9f9
    style TORCH_MODULE fill:#f9f9f9
    style STATIONARY_IMPL fill:#f9f9f9
    style NONSTAT_IMPL fill:#f9f9f9
```

Sources: [README.md:16-18](), [README.md:32-60](), [noisereduce/spectralgate/__init__.py:1-9]()

### Noise Characteristics Assessment

```mermaid
graph LR
    subgraph "Stationary Noise Patterns"
        CONST_NOISE["Constant background hum"]
        FAN_NOISE["Fan or motor noise"]  
        ELECTRICAL["Electrical interference"]
        WHITE_NOISE["White/pink noise"]
    end
    
    subgraph "Non-stationary Noise Patterns"
        TRAFFIC["Traffic sounds"]
        CROWD["Crowd chatter"]
        WIND["Wind noise"]
        VARIABLE["Variable machinery"]
    end
    
    subgraph "Algorithm Mapping"
        CONST_NOISE --> STAT_ALG["SpectralGateStationary"]
        FAN_NOISE --> STAT_ALG
        ELECTRICAL --> STAT_ALG
        WHITE_NOISE --> STAT_ALG
        
        TRAFFIC --> NONSTAT_ALG["SpectralGateNonStationary"]
        CROWD --> NONSTAT_ALG
        WIND --> NONSTAT_ALG
        VARIABLE --> NONSTAT_ALG
    end
    
    subgraph "Special Cases"
        GPU_REQ["GPU Available"] --> TORCH_ALG["StreamedTorchGate"]
        REALTIME["Real-time Processing"] --> TORCH_ALG
        NN_INTEGRATION["Neural Network"] --> TORCH_ALG
    end
```

Sources: [README.md:32-47](), [README.md:49-59](), [README.md:180-191]()

## Algorithm Comparison

### Processing Characteristics

| Aspect | Stationary | Non-stationary | PyTorch |
|--------|------------|----------------|---------|
| **Noise Profile** | Fixed throughout signal | Adaptive over time | Configurable (both modes) |
| **Computational Cost** | Low | Medium | Low (GPU) / Medium (CPU) |
| **Memory Usage** | Low | Medium | Variable (batch-dependent) |
| **Real-time Capability** | Yes | Limited | Yes (GPU) |
| **Signal Length** | Any | Best for < 60s segments | Any |
| **Required Input** | Signal + optional noise sample | Signal only | Signal only |

### Parameter Mapping

| Functionality | Stationary Parameters | Non-stationary Parameters | PyTorch Parameters |
|---------------|----------------------|---------------------------|-------------------|
| **Threshold Control** | `n_std_thresh_stationary` | `thresh_n_mult_nonstationary` | `n_std_thresh_stationary` |
| **Time Adaptation** | N/A | `time_constant_s` | `n_movemean_nonstationary` |
| **Mask Shaping** | `prop_decrease` | `sigmoid_slope_nonstationary` | `temp_coeff_nonstationary` |
| **Frequency Smoothing** | `freq_mask_smooth_hz` | `freq_mask_smooth_hz` | `freq_mask_smooth_hz` |
| **Time Smoothing** | `time_mask_smooth_ms` | `time_mask_smooth_ms` | `time_mask_smooth_ms` |

Sources: [README.md:82-147](), [README.md:164-178]()

## Implementation Code Mapping

### Entry Point Resolution

```mermaid
flowchart TD
    REDUCE_NOISE["reduce_noise()"] --> PARAM_CHECK{"Parameter Analysis"}
    
    PARAM_CHECK --> USE_TORCH_TRUE["use_torch=True"]
    PARAM_CHECK --> USE_TORCH_FALSE["use_torch=False"]
    
    USE_TORCH_TRUE --> STREAMED_TORCH["StreamedTorchGate<br/>noisereduce.spectralgate.streamed_torch_gate"]
    
    USE_TORCH_FALSE --> STATIONARY_CHECK{"stationary parameter"}
    
    STATIONARY_CHECK -->|"stationary=True"| STAT_CLASS["SpectralGateStationary<br/>noisereduce.spectralgate.stationary"]
    STATIONARY_CHECK -->|"stationary=False"| NONSTAT_CLASS["SpectralGateNonStationary<br/>noisereduce.spectralgate.nonstationary"]
    
    subgraph "Alternative Entry Points"
        TORCHGATE_DIRECT["TorchGate nn.Module<br/>noisereduce.torchgate"]
    end
    
    TORCHGATE_DIRECT --> TORCH_GATE_IMPL["TorchGate implementation"]
    STREAMED_TORCH --> TORCH_BACKEND["Torch backend processing"]
```

Sources: [noisereduce/spectralgate/__init__.py:1-9](), [README.md:143-147](), [README.md:149-163]()

### Algorithm Processing Pipeline

```mermaid
graph TD
    subgraph "Stationary Pipeline"
        STAT_INPUT["Audio + Optional Noise"] --> STAT_NOISE_STATS["Noise Statistics Calculation"]
        STAT_NOISE_STATS --> STAT_THRESHOLD["Fixed Threshold Generation"]
        STAT_THRESHOLD --> STAT_MASK["Statistical Mask Creation"]
        STAT_MASK --> STAT_OUTPUT["Enhanced Audio"]
    end
    
    subgraph "Non-stationary Pipeline"  
        NONSTAT_INPUT["Audio Signal"] --> NONSTAT_SPECTROGRAM["Spectrogram Analysis"]
        NONSTAT_SPECTROGRAM --> NONSTAT_SMOOTH["Time-smoothed Spectrogram<br/>(IIR filter forward/backward)"]
        NONSTAT_SMOOTH --> NONSTAT_ADAPTIVE["Adaptive Threshold Computation"]
        NONSTAT_ADAPTIVE --> NONSTAT_MASK["Dynamic Mask Generation"]
        NONSTAT_MASK --> NONSTAT_OUTPUT["Enhanced Audio"]
    end
    
    subgraph "PyTorch Pipeline"
        TORCH_INPUT["Tensor Input"] --> TORCH_STFT["GPU-accelerated STFT"]
        TORCH_STFT --> TORCH_GATE["Configurable Spectral Gating"]
        TORCH_GATE --> TORCH_ISTFT["GPU-accelerated ISTFT"]
        TORCH_ISTFT --> TORCH_OUTPUT["Tensor Output"]
    end
```

Sources: [README.md:39-47](), [README.md:54-59](), [README.md:149-163]()

## Parameter Selection Guidelines

### Stationary Algorithm Parameters

For `SpectralGateStationary` via `reduce_noise(stationary=True)`:

- **`n_std_thresh_stationary`** (default: 1.5): Controls sensitivity to noise detection
  - Lower values (1.0-1.2): More aggressive noise removal, risk of signal distortion
  - Higher values (2.0-3.0): Conservative noise removal, preserves signal quality
  
- **`prop_decrease`** (default: 1.0): Controls the proportion of noise reduction
  - 0.5: 50% noise reduction, gentler processing
  - 1.0: 100% noise removal, maximum effect

### Non-stationary Algorithm Parameters

For `SpectralGateNonStationary` via `reduce_noise(stationary=False)`:

- **`time_constant_s`** (default: 2.0): Time scale for noise floor estimation
  - 0.5-1.0 seconds: Fast adaptation for rapidly changing noise
  - 2.0-5.0 seconds: Stable adaptation for moderate noise variation
  
- **`thresh_n_mult_nonstationary`** (default: 1): Threshold multiplier
- **`sigmoid_slope_nonstationary`** (default: 10): Controls mask transition sharpness

### PyTorch Algorithm Parameters

For `StreamedTorchGate` via `reduce_noise(use_torch=True)` or `TorchGate`:

- **`nonstationary`** (boolean): Chooses between stationary and non-stationary modes
- **`n_movemean_nonstationary`**: Moving average window for non-stationary mode
- **`temp_coeff_nonstationary`**: Temperature coefficient for sigmoid masking

Sources: [README.md:82-147](), [README.md:164-178]()

## Performance Characteristics

### Computational Requirements

| Algorithm | CPU Usage | Memory Usage | GPU Acceleration | Batch Processing |
|-----------|-----------|--------------|------------------|------------------|
| **Stationary** | Low | Low | No | Via chunking |
| **Non-stationary** | Medium | Medium | No | Via chunking |
| **PyTorch** | Low (GPU) / Medium (CPU) | Variable | Yes | Native support |

### Recommended Use Cases

**Choose Stationary when:**
- Dealing with consistent background noise (HVAC, electrical hum)
- Processing long audio files with limited computational resources
- You have a representative noise sample
- Signal quality preservation is critical

**Choose Non-stationary when:**
- Noise characteristics change over time
- Processing speech or bioacoustic signals
- No separate noise sample is available
- Moderate computational resources are acceptable

**Choose PyTorch when:**
- GPU acceleration is available
- Integrating with neural network pipelines
- Processing large batches of audio
- Real-time processing requirements

Sources: [README.md:180-191](), [README.md:20-24](), [README.md:25-30]()

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [noisereduce/spectralgate/streamed_torch_gate.py](noisereduce/spectralgate/streamed_torch_gate.py)
- [noisereduce/torchgate/__init__.py](noisereduce/torchgate/__init__.py)
- [noisereduce/torchgate/torchgate.py](noisereduce/torchgate/torchgate.py)

</details>



This document covers the PyTorch-based implementation of spectral gating in noisereduce, focusing on GPU acceleration and neural network integration patterns. The PyTorch integration provides a native `torch.nn.Module` interface for efficient computation and seamless integration with existing PyTorch workflows.

For basic noise reduction usage, see [Core API Reference](#3.1). For algorithm selection guidance, see [Algorithm Selection Guide](#3.2). For technical implementation details, see [PyTorch Implementation Details](#4.4). For practical examples and tutorials, see [PyTorch Integration Examples](#5.2).

## PyTorch Integration Architecture

The PyTorch integration provides two primary interfaces for accessing GPU-accelerated spectral gating:

```mermaid
graph TB
    subgraph "User Interface Layer"
        REDUCE_NOISE["reduce_noise()"]
        TORCHGATE_DIRECT["TorchGate"]
    end
    
    subgraph "PyTorch Backend"
        STREAMED_TORCH["StreamedTorchGate"]
        TORCHGATE_MODULE["TorchGate Module"]
    end
    
    subgraph "Core Processing"
        STFT_OPS["STFT Operations"]
        MASK_GEN["Mask Generation"]
        CONV_OPS["Convolution Operations"]
    end
    
    subgraph "Device Management"
        CPU_DEVICE["CPU Device"]
        CUDA_DEVICE["CUDA Device"]
    end
    
    REDUCE_NOISE -->|"use_torch=True"| STREAMED_TORCH
    TORCHGATE_DIRECT --> TORCHGATE_MODULE
    STREAMED_TORCH --> TORCHGATE_MODULE
    
    TORCHGATE_MODULE --> STFT_OPS
    TORCHGATE_MODULE --> MASK_GEN
    TORCHGATE_MODULE --> CONV_OPS
    
    TORCHGATE_MODULE --> CPU_DEVICE
    TORCHGATE_MODULE --> CUDA_DEVICE
    
    style TORCHGATE_MODULE fill:#f9f9f9
    style REDUCE_NOISE fill:#e1f5fe
    style TORCHGATE_DIRECT fill:#e8f5e8
```

**PyTorch Integration Flow**
Sources: [noisereduce/torchgate/torchgate.py:7-265](), [noisereduce/spectralgate/streamed_torch_gate.py:7-88]()

## TorchGate Module Usage

The `TorchGate` class provides a native PyTorch `nn.Module` interface for spectral gating operations:

```mermaid
flowchart TD
    INIT["TorchGate.__init__()"]
    CONFIG["Configuration Parameters"]
    FORWARD["forward() Method"]
    
    subgraph "Processing Pipeline"
        STFT["torch.stft()"]
        MASK_CALC["Mask Calculation"]
        MASK_SMOOTH["Mask Smoothing"]
        ISTFT["torch.istft()"]
    end
    
    subgraph "Mask Types"
        STAT_MASK["_stationary_mask()"]
        NONSTAT_MASK["_nonstationary_mask()"]
    end
    
    subgraph "Device Operations"
        TENSOR_OPS["Tensor Operations"]
        GPU_ACCEL["GPU Acceleration"]
    end
    
    INIT --> CONFIG
    CONFIG --> FORWARD
    FORWARD --> STFT
    STFT --> MASK_CALC
    
    MASK_CALC --> STAT_MASK
    MASK_CALC --> NONSTAT_MASK
    
    STAT_MASK --> MASK_SMOOTH
    NONSTAT_MASK --> MASK_SMOOTH
    MASK_SMOOTH --> ISTFT
    
    FORWARD --> TENSOR_OPS
    TENSOR_OPS --> GPU_ACCEL
```

**TorchGate Processing Pipeline**
Sources: [noisereduce/torchgate/torchgate.py:200-264](), [noisereduce/torchgate/torchgate.py:127-198]()

## Device Management

The PyTorch integration handles device placement and memory management automatically:

| Component | Device Handling | Memory Management |
|-----------|----------------|-------------------|
| `TorchGate` | Manual `.to(device)` | Automatic gradient management with `@torch.no_grad()` |
| `StreamedTorchGate` | Automatic fallback to CPU if CUDA unavailable | Automatic CPU/GPU transfers in chunked processing |
| Tensor Operations | Preserves input device placement | Memory-efficient STFT operations |

### Device Selection Pattern

```mermaid
graph LR
    INPUT["Input Audio Tensor"]
    DEVICE_CHECK{"CUDA Available?"}
    CUDA_PATH["CUDA Device Processing"]
    CPU_PATH["CPU Device Processing"]
    OUTPUT["Enhanced Audio Tensor"]
    
    INPUT --> DEVICE_CHECK
    DEVICE_CHECK -->|"Yes"| CUDA_PATH
    DEVICE_CHECK -->|"No"| CPU_PATH
    CUDA_PATH --> OUTPUT
    CPU_PATH --> OUTPUT
    
    CUDA_PATH --> TENSOR_CUDA["torch.cuda.is_available()"]
    CPU_PATH --> TENSOR_CPU["torch.device('cpu')"]
```

**Device Selection Logic**
Sources: [noisereduce/spectralgate/streamed_torch_gate.py:53](), [README.md:155]()

## Neural Network Integration

The `TorchGate` module integrates seamlessly with existing PyTorch neural networks:

### Integration Patterns

| Pattern | Use Case | Implementation |
|---------|----------|----------------|
| **Preprocessing Layer** | Clean audio before feature extraction | Chain `TorchGate` before CNN/RNN layers |
| **End-to-End Training** | Learnable noise reduction parameters | Include in loss computation and backpropagation |
| **Inference Pipeline** | Real-time audio enhancement | Batch processing with GPU acceleration |

### Parameter Configuration

The `TorchGate` constructor accepts the following key parameters for neural network integration:

```mermaid
graph TB
    subgraph "Audio Parameters"
        SR["sr: Sample Rate"]
        NFFT["n_fft: FFT Size"]
        HOP["hop_length: Hop Size"]
        WIN["win_length: Window Size"]
    end
    
    subgraph "Algorithm Parameters"
        NONSTAT["nonstationary: Algorithm Type"]
        PROP["prop_decrease: Signal Reduction"]
        THRESH["n_std_thresh_stationary: Threshold"]
    end
    
    subgraph "Smoothing Parameters"
        FREQ_SMOOTH["freq_mask_smooth_hz: Frequency Smoothing"]
        TIME_SMOOTH["time_mask_smooth_ms: Time Smoothing"]
    end
    
    subgraph "TorchGate Module"
        TORCHGATE["TorchGate(...)"]
    end
    
    SR --> TORCHGATE
    NFFT --> TORCHGATE
    HOP --> TORCHGATE
    WIN --> TORCHGATE
    NONSTAT --> TORCHGATE
    PROP --> TORCHGATE
    THRESH --> TORCHGATE
    FREQ_SMOOTH --> TORCHGATE
    TIME_SMOOTH --> TORCHGATE
```

**TorchGate Parameter Configuration**
Sources: [noisereduce/torchgate/torchgate.py:32-71](), [README.md:165-178]()

## Performance Considerations

The PyTorch implementation provides significant performance benefits through GPU acceleration and optimized tensor operations:

### Performance Characteristics

| Operation | CPU Implementation | PyTorch Implementation | Performance Gain |
|-----------|-------------------|----------------------|-------------------|
| STFT/ISTFT | NumPy + SciPy | Native PyTorch CUDA | 5-10x faster on GPU |
| Mask Generation | Iterative processing | Vectorized tensor operations | 3-5x faster |
| Convolution Smoothing | Manual implementation | `torch.nn.functional.conv2d` | 2-4x faster |

### Memory Management

The PyTorch integration includes automatic memory management features:

- **Gradient Disabled**: All operations use `@torch.no_grad()` decorator to prevent gradient computation
- **Device Consistency**: Automatic tensor device placement matching input tensors
- **Buffer Registration**: Smoothing filters registered as buffers for efficient GPU memory usage

Sources: [noisereduce/torchgate/torchgate.py:31](), [noisereduce/torchgate/torchgate.py:71](), [noisereduce/spectralgate/streamed_torch_gate.py:84-87]()

## API Integration Patterns

The PyTorch integration supports two primary usage patterns:

### Direct TorchGate Usage

For neural network integration and custom processing pipelines:

```python
# Direct instantiation and usage
tg = TorchGate(sr=16000, nonstationary=True).to(device)
enhanced_audio = tg(noisy_audio_tensor)
```

### Indirect Usage via reduce_noise

For compatibility with existing workflows while leveraging GPU acceleration:

```python
# Enable PyTorch backend in reduce_noise
enhanced_audio = reduce_noise(y=audio, sr=16000, use_torch=True, device="cuda")
```

### Parameter Mapping

| reduce_noise Parameter | TorchGate Parameter | Notes |
|----------------------|-------------------|-------|
| `stationary` | `nonstationary` | Inverted boolean logic |
| `time_constant_s` | `n_movemean_nonstationary` | Converted to frame count |
| `sigmoid_slope_nonstationary` | `temp_coeff_nonstationary` | Inverted relationship |

Sources: [noisereduce/spectralgate/streamed_torch_gate.py:66-79](), [README.md:143-146]()

---

# Page: Algorithm Reference

# Algorithm Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [noisereduce/spectralgate/__init__.py](noisereduce/spectralgate/__init__.py)
- [noisereduce/spectralgate/base.py](noisereduce/spectralgate/base.py)

</details>



This document provides deep technical documentation of the spectral gating algorithms implemented in noisereduce, covering their mathematical foundations, implementation details, and architectural relationships. This reference focuses on the core algorithmic components and their interactions within the spectral processing pipeline.

For practical usage guidance and parameter selection, see [Core API Reference](#3.1) and [Algorithm Selection Guide](#3.2). For implementation-specific details of individual algorithms, see the sub-sections: [Spectral Gating Fundamentals](#4.1), [Stationary Noise Reduction](#4.2), [Non-Stationary Noise Reduction](#4.3), and [PyTorch Implementation Details](#4.4).

## Algorithm Overview

The noisereduce library implements three distinct spectral gating algorithms, each designed for different noise characteristics and computational requirements. All algorithms share a common foundation based on Short-Time Fourier Transform (STFT) analysis and spectral masking techniques.

### Algorithm Classification

| Algorithm Class | Noise Type | Computational Backend | Primary Use Case |
|-----------------|------------|----------------------|------------------|
| `SpectralGateStationary` | Constant characteristics | NumPy/SciPy | Consistent background noise |
| `SpectralGateNonStationary` | Time-varying characteristics | NumPy/SciPy | Dynamic/adaptive noise |
| `StreamedTorchGate` | Any type | PyTorch/GPU | High-performance processing |

## Class Architecture

The algorithm implementations follow a hierarchical class structure with shared base functionality and specialized processing engines.

```mermaid
classDiagram
    class SpectralGate {
        +__init__(y, sr, prop_decrease, ...)
        +get_traces(start_frame, end_frame)
        +filter_chunk(start_frame, end_frame)
        +_do_filter(chunk)*
        -_generate_mask_smoothing_filter()
        -_smoothing_filter
        -_read_chunk()
        -_iterate_chunk()
    }
    
    class SpectralGateStationary {
        +_do_filter(chunk)
        -_estimate_noise_profile()
        -_calculate_threshold_mask()
        -_apply_spectral_gating()
    }
    
    class SpectralGateNonStationary {
        +_do_filter(chunk) 
        -_adaptive_noise_estimation()
        -_dynamic_threshold_calculation()
        -_time_smoothed_masking()
    }
    
    class StreamedTorchGate {
        +forward(audio_tensor)
        +_torch_stft()
        +_torch_masking()
        +_torch_istft()
        -device
        -requires_grad
    }
    
    SpectralGate <|-- SpectralGateStationary
    SpectralGate <|-- SpectralGateNonStationary
    SpectralGate <|.. StreamedTorchGate
    
    note for SpectralGate "_do_filter() is abstract method implemented by subclasses"
    note for StreamedTorchGate "PyTorch-based implementation with optional GPU acceleration"
```

**Sources:** [noisereduce/spectralgate/__init__.py:1-9](), [noisereduce/spectralgate/base.py:32-227]()

## Algorithm Selection Flow

The system provides multiple entry points and automatic algorithm selection based on user parameters and available dependencies.

```mermaid
flowchart TD
    INPUT["Audio Signal + Parameters"] --> API_ENTRY{"Entry Point"}
    
    API_ENTRY -->|"reduce_noise()"| REDUCE_NOISE["reduce_noise Function"]
    API_ENTRY -->|"TorchGate Module"| TORCH_GATE["TorchGate Interface"]
    
    REDUCE_NOISE --> BACKEND_CHOICE{"use_torch Parameter"}
    BACKEND_CHOICE -->|"True"| TORCH_CHECK{"PyTorch Available?"}
    BACKEND_CHOICE -->|"False"| CLASSIC_CHOICE{"stationary Parameter"}
    
    TORCH_CHECK -->|"Yes"| STREAMED_TORCH["StreamedTorchGate"]
    TORCH_CHECK -->|"No"| FALLBACK["Fallback to Classic"]
    
    CLASSIC_CHOICE -->|"True"| STATIONARY["SpectralGateStationary"]
    CLASSIC_CHOICE -->|"False"| NONSTATIONARY["SpectralGateNonStationary"]
    FALLBACK --> CLASSIC_CHOICE
    
    TORCH_GATE --> TORCH_NATIVE["TorchGate Core Engine"]
    
    STATIONARY --> OUTPUT["Processed Audio"]
    NONSTATIONARY --> OUTPUT
    STREAMED_TORCH --> OUTPUT
    TORCH_NATIVE --> OUTPUT
    
    style REDUCE_NOISE fill:#f9f9f9
    style TORCH_GATE fill:#f9f9f9  
    style STATIONARY fill:#f0f0f0
    style NONSTATIONARY fill:#f0f0f0
    style STREAMED_TORCH fill:#f0f0f0
```

**Sources:** [noisereduce/spectralgate/__init__.py:3-9]()

## Core Processing Pipeline

All algorithms implement a common spectral processing pipeline with algorithm-specific variations in mask generation and noise estimation.

```mermaid
flowchart LR
    subgraph INPUT["Input Processing"]
        AUDIO["Raw Audio Signal"]
        PARAMS["Algorithm Parameters"]
        CHUNK_CONFIG["Chunking Configuration"]
    end
    
    subgraph SPECTRAL["Spectral Analysis"]
        STFT["STFT Computation<br/>(_n_fft, _hop_length)"]
        SPECTROGRAM["Complex Spectrogram"]
        MAGNITUDE["Magnitude Spectrum"]
    end
    
    subgraph NOISE_EST["Noise Estimation"]
        STAT_NOISE["Statistical Profile<br/>(Stationary)"]
        ADAPT_NOISE["Adaptive Estimation<br/>(Non-Stationary)"]
        TORCH_NOISE["PyTorch Estimation<br/>(GPU-based)"]
    end
    
    subgraph MASKING["Mask Generation"]
        THRESHOLD["Threshold Calculation"]
        MASK_GEN["Binary/Soft Mask"]
        SMOOTH["Mask Smoothing<br/>(_smoothing_filter)"]
    end
    
    subgraph RECONSTRUCTION["Signal Reconstruction"]
        MASK_APPLY["Spectral Masking"]
        ISTFT["Inverse STFT"]
        OUTPUT_AUDIO["Denoised Audio"]
    end
    
    AUDIO --> STFT
    PARAMS --> THRESHOLD
    CHUNK_CONFIG --> STFT
    
    STFT --> SPECTROGRAM
    SPECTROGRAM --> MAGNITUDE
    
    MAGNITUDE --> STAT_NOISE
    MAGNITUDE --> ADAPT_NOISE  
    MAGNITUDE --> TORCH_NOISE
    
    STAT_NOISE --> THRESHOLD
    ADAPT_NOISE --> THRESHOLD
    TORCH_NOISE --> THRESHOLD
    
    THRESHOLD --> MASK_GEN
    MASK_GEN --> SMOOTH
    SMOOTH --> MASK_APPLY
    
    SPECTROGRAM --> MASK_APPLY
    MASK_APPLY --> ISTFT
    ISTFT --> OUTPUT_AUDIO
```

**Sources:** [noisereduce/spectralgate/base.py:76-98](), [noisereduce/spectralgate/base.py:144-161]()

## Common Infrastructure Features

### Chunking and Memory Management

The `SpectralGate` base class implements sophisticated chunking mechanisms for processing large audio files without memory overflow.

```mermaid
graph TD
    AUDIO_INPUT["Audio Input<br/>(n_channels, n_frames)"] --> CHUNK_CALC["Chunk Size Calculation<br/>(_chunk_size)"]
    
    CHUNK_CALC --> PADDING["Chunk Padding<br/>(padding parameter)"]
    PADDING --> PARALLEL["Parallel Processing<br/>(n_jobs parameter)"]
    
    PARALLEL --> CHUNK1["Chunk 1<br/>filter_chunk()"]
    PARALLEL --> CHUNK2["Chunk 2<br/>filter_chunk()"]
    PARALLEL --> CHUNKN["Chunk N<br/>filter_chunk()"]
    
    CHUNK1 --> MEMMAP["Memory Mapping<br/>(tempfile)"]
    CHUNK2 --> MEMMAP
    CHUNKN --> MEMMAP
    
    MEMMAP --> CONCAT["Result Concatenation<br/>get_traces()"]
    CONCAT --> OUTPUT["Final Output"]
    
    style CHUNK_CALC fill:#f9f9f9
    style PARALLEL fill:#f9f9f9
    style MEMMAP fill:#f9f9f9
```

**Sources:** [noisereduce/spectralgate/base.py:167-227](), [noisereduce/spectralgate/base.py:144-161]()

### Mask Smoothing Infrastructure

The smoothing system applies 2D convolution filters to reduce artifacts in the spectral mask.

| Parameter | Purpose | Implementation |
|-----------|---------|----------------|
| `freq_mask_smooth_hz` | Frequency domain smoothing | Converted to FFT bins via `sr/(n_fft/2)` |
| `time_mask_smooth_ms` | Time domain smoothing | Converted to frames via `hop_length/sr` |
| `_smoothing_filter` | 2D convolution kernel | Generated by `_smoothing_filter()` function |

The smoothing filter is created as an outer product of linear ramps in both frequency and time dimensions:

```python
# From _smoothing_filter function
smoothing_filter = np.outer(freq_ramp, time_ramp)
smoothing_filter = smoothing_filter / np.sum(smoothing_filter)
```

**Sources:** [noisereduce/spectralgate/base.py:7-29](), [noisereduce/spectralgate/base.py:99-128]()

### STFT Configuration

All algorithms use consistent STFT parameters managed by the base class:

| Parameter | Default Behavior | Purpose |
|-----------|------------------|---------|
| `_n_fft` | User-specified | FFT window size |
| `_win_length` | `_n_fft` if None | Analysis window length |
| `_hop_length` | `_win_length // 4` if None | Frame advance |

**Sources:** [noisereduce/spectralgate/base.py:76-86]()

## Implementation Dependencies

The algorithm availability depends on runtime dependencies and system configuration:

```mermaid
graph LR
    NUMPY["NumPy/SciPy<br/>Base Dependencies"] --> STAT["SpectralGateStationary"]
    NUMPY --> NONSTAT["SpectralGateNonStationary"]
    
    TORCH_CHECK{"PyTorch Available?<br/>TORCH_AVAILABLE"} -->|"True"| TORCH_ALGO["StreamedTorchGate"]
    TORCH_CHECK -->|"False"| IMPORT_ERROR["ImportError<br/>Fallback to NumPy"]
    
    IMPORT_ERROR --> STAT
    IMPORT_ERROR --> NONSTAT
    
    JOBLIB["Joblib"] --> PARALLEL["Parallel Processing<br/>(n_jobs > 1)"]
    TQDM["tqdm"] --> PROGRESS["Progress Bars<br/>(use_tqdm=True)"]
    
    PARALLEL --> STAT
    PARALLEL --> NONSTAT
    PROGRESS --> STAT
    PROGRESS --> NONSTAT
```

**Sources:** [noisereduce/spectralgate/__init__.py:3-9](), [noisereduce/spectralgate/base.py:2-4]()

---

# Page: Spectral Gating Fundamentals

# Spectral Gating Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [noisereduce/spectralgate/base.py](noisereduce/spectralgate/base.py)
- [noisereduce/spectralgate/utils.py](noisereduce/spectralgate/utils.py)

</details>



## Purpose and Scope

This document explains the fundamental concepts underlying all spectral gating algorithms in the noisereduce library. It covers the core mathematical operations, signal processing pipeline, and implementation patterns shared across both stationary and non-stationary noise reduction approaches.

For specific algorithm implementations, see [Stationary Noise Reduction](#4.2) and [Non-Stationary Noise Reduction](#4.3). For PyTorch-specific implementation details, see [PyTorch Implementation Details](#4.4).

## Core Spectral Gating Concept

Spectral gating is a frequency-domain noise reduction technique that operates on the principle of frequency-selective thresholding. The algorithm transforms audio signals into spectrograms, estimates noise characteristics per frequency band, and applies dynamic masks to attenuate noise components while preserving signal content.

The fundamental approach involves three key phases:

1. **Spectral Analysis**: Convert time-domain signals to frequency-domain representations using Short-Time Fourier Transform (STFT)
2. **Threshold Estimation**: Calculate frequency-specific noise thresholds based on signal statistics
3. **Selective Attenuation**: Apply computed masks to reduce noise below established thresholds

```mermaid
flowchart TD
    INPUT["Audio Signal y(t)"]
    STFT["Short-Time Fourier Transform"]
    SPEC["Spectrogram Y(f,t)"]
    THRESH["Threshold Estimation"]
    MASK["Mask Generation M(f,t)"]
    APPLY["Mask Application"]
    ISTFT["Inverse STFT"]
    OUTPUT["Denoised Signal"]
    
    INPUT --> STFT
    STFT --> SPEC
    SPEC --> THRESH
    THRESH --> MASK
    SPEC --> APPLY
    MASK --> APPLY
    APPLY --> ISTFT
    ISTFT --> OUTPUT
```

**Spectral Gating Processing Pipeline**

Sources: [README.md:13-14](), [README.md:32-47]()

## STFT Processing and Spectrogram Generation

The Short-Time Fourier Transform forms the foundation of spectral gating by converting temporal audio signals into time-frequency representations. The `SpectralGate` base class manages STFT parameters and chunk-based processing for efficient memory usage.

### STFT Parameter Configuration

The STFT operation is controlled by three primary parameters managed in the `SpectralGate` constructor:

| Parameter | Purpose | Default Calculation |
|-----------|---------|-------------------|
| `n_fft` | FFT window size | 1024 samples |
| `win_length` | Analysis window length | `n_fft` if unspecified |
| `hop_length` | Frame advance | `win_length // 4` if unspecified |

```mermaid
graph LR
    subgraph "STFT Configuration in SpectralGate"
        NFFT["_n_fft<br/>FFT Size"]
        WINLEN["_win_length<br/>Window Length"]
        HOPLEN["_hop_length<br/>Hop Length"]
        
        NFFT --> WINLEN
        WINLEN --> HOPLEN
        
        WINLEN --> FREQ_RES["Frequency<br/>Resolution"]
        HOPLEN --> TIME_RES["Time<br/>Resolution"]
    end
```

**STFT Parameter Dependencies in SpectralGate Class**

The time-frequency resolution trade-off is fundamental to spectral gating performance. Larger `n_fft` values provide better frequency resolution but reduce temporal precision, while smaller values offer improved time resolution at the expense of frequency discrimination.

### Chunk-Based Processing

The `SpectralGate` class implements chunk-based processing to handle large audio files efficiently. The chunking system manages memory usage while maintaining signal continuity through padding mechanisms.

```mermaid
flowchart TD
    SIGNAL["Input Signal"]
    CHUNKER["Chunk Generation"]
    PAD["Padding Application"]
    PROCESS["_do_filter Processing"]
    EXTRACT["Chunk Extraction"]
    COMBINE["Signal Reconstruction"]
    
    SIGNAL --> CHUNKER
    CHUNKER --> PAD
    PAD --> PROCESS
    PROCESS --> EXTRACT
    EXTRACT --> COMBINE
    
    subgraph "Chunk Processing Parameters"
        CHUNK_SIZE["_chunk_size"]
        PADDING["padding"]
        N_JOBS["n_jobs"]
    end
    
    CHUNKER --> CHUNK_SIZE
    PAD --> PADDING
    COMBINE --> N_JOBS
```

**Chunk-Based Processing Architecture**

Sources: [noisereduce/spectralgate/base.py:32-86](), [noisereduce/spectralgate/base.py:144-227]()

## Mask Generation and Smoothing

Spectral gating effectiveness depends on accurate mask generation that distinguishes signal from noise components. The masking process involves threshold comparison followed by spatial smoothing to reduce artifacts.

### Threshold-Based Mask Generation

Masks are binary or continuous-valued matrices that determine the attenuation applied to each time-frequency bin. The specific threshold calculation varies between stationary and non-stationary algorithms, but the general principle involves comparing spectral magnitudes against frequency-specific noise floors.

### Smoothing Filter Application

The `_smoothing_filter` function generates 2D convolution kernels for mask smoothing across both frequency and time dimensions. This smoothing reduces musical noise artifacts that result from abrupt spectral changes.

```mermaid
graph TB
    subgraph "Mask Smoothing Pipeline"
        FREQ_PARAM["freq_mask_smooth_hz"]
        TIME_PARAM["time_mask_smooth_ms"]
        
        FREQ_CALC["n_grad_freq = int(freq_mask_smooth_hz / (sr / (n_fft / 2)))"]
        TIME_CALC["n_grad_time = int(time_mask_smooth_ms / ((hop_length / sr) * 1000))"]
        
        FILTER_GEN["_smoothing_filter(n_grad_freq, n_grad_time)"]
        
        FREQ_PARAM --> FREQ_CALC
        TIME_PARAM --> TIME_CALC
        FREQ_CALC --> FILTER_GEN
        TIME_CALC --> FILTER_GEN
        
        OUTER_PROD["np.outer(freq_kernel, time_kernel)"]
        NORMALIZE["filter / np.sum(filter)"]
        
        FILTER_GEN --> OUTER_PROD
        OUTER_PROD --> NORMALIZE
    end
```

**Smoothing Filter Generation Process**

The smoothing filter uses linear ramps in both dimensions to create gradual transitions. The filter size is calculated based on physical units (Hz for frequency, ms for time) and converted to appropriate bin counts based on STFT parameters.

### Utility Functions

The spectral gating pipeline employs several utility functions for signal conditioning:

- `_amp_to_db`: Converts amplitude spectrograms to decibel scale with dynamic range limiting
- `sigmoid`: Applies smooth thresholding for non-stationary mask generation

Sources: [noisereduce/spectralgate/base.py:7-29](), [noisereduce/spectralgate/base.py:99-128](), [noisereduce/spectralgate/utils.py:4-16]()

## Signal Reconstruction

After mask application, the modified spectrogram is converted back to the time domain through inverse STFT. The reconstruction process must maintain phase relationships while applying the computed attenuation.

### Mask Application Strategy

Spectral gating applies masks multiplicatively to complex spectrograms, preserving phase information while attenuating magnitude components. The `prop_decrease` parameter controls the maximum attenuation level, allowing partial noise reduction rather than complete suppression.

The general mask application follows:
```
Y_filtered(f,t) = Y_original(f,t) * M(f,t)
```

Where `M(f,t)` represents the smoothed mask values between 0 and 1.

### Implementation Architecture

The `SpectralGate` base class provides the fundamental processing framework, with algorithm-specific implementations in derived classes. The abstract `_do_filter` method serves as the primary extension point for different noise reduction strategies.

```mermaid
classDiagram
    class SpectralGate {
        +__init__(y, sr, prop_decrease, ...)
        +get_traces(start_frame, end_frame)
        +filter_chunk(start_frame, end_frame)
        +_do_filter(chunk)* 
        -_generate_mask_smoothing_filter()
        -_smoothing_filter
        -_read_chunk()
        -_get_filtered_chunk()
    }
    
    class SpectralGateStationary {
        +_do_filter(chunk)
        -_calculate_noise_statistics()
        -_generate_stationary_mask()
    }
    
    class SpectralGateNonStationary {
        +_do_filter(chunk)
        -_calculate_time_varying_threshold()
        -_generate_adaptive_mask()
    }
    
    SpectralGate <|-- SpectralGateStationary
    SpectralGate <|-- SpectralGateNonStationary
    
    note for SpectralGate "_do_filter is abstract method\nimplemented by subclasses"
```

**SpectralGate Class Hierarchy**

The base class handles all common operations including STFT computation, chunk management, mask smoothing, and signal reconstruction. Derived classes implement algorithm-specific mask generation through the `_do_filter` method.

Sources: [noisereduce/spectralgate/base.py:158-160](), [noisereduce/spectralgate/base.py:32-49](), [README.md:39-59]()

---

# Page: Stationary Noise Reduction

# Stationary Noise Reduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [noisereduce/spectralgate/stationary.py](noisereduce/spectralgate/stationary.py)
- [noisereduce/spectralgate/utils.py](noisereduce/spectralgate/utils.py)

</details>



## Purpose and Scope

This document covers the stationary noise reduction algorithm implemented in the `SpectralGateStationary` class. This algorithm is designed for scenarios where the noise characteristics remain relatively constant throughout the audio signal, such as steady background hum, air conditioning noise, or consistent electronic interference.

The stationary algorithm differs from the non-stationary approach by using a fixed noise profile derived from a noise sample to establish consistent thresholds across the entire signal. For adaptive noise reduction that handles time-varying noise characteristics, see [Non-Stationary Noise Reduction](#4.3). For general spectral gating concepts, see [Spectral Gating Fundamentals](#4.1).

## Class Structure and Inheritance

### SpectralGateStationary Architecture

```mermaid
classDiagram
    class SpectralGate {
        +__init__(y, sr, chunk_size, ...)
        +_setup_mask_smoothing()
        +_get_mask_smoothing_filter()
        +_do_filter(chunk)*
        +filter()
    }
    
    class SpectralGateStationary {
        +n_std_thresh_stationary: float
        +y_noise: ndarray
        +mean_freq_noise: ndarray
        +std_freq_noise: ndarray
        +noise_thresh: ndarray
        +__init__(y, sr, y_noise, n_std_thresh_stationary, ...)
        +spectral_gating_stationary(chunk)
        +_do_filter(chunk)
    }
    
    SpectralGate <|-- SpectralGateStationary
    
    note for SpectralGateStationary "Implements stationary noise reduction\nusing fixed noise profile estimation"
```

The `SpectralGateStationary` class inherits from the base `SpectralGate` class and implements the abstract `_do_filter` method to provide stationary-specific noise reduction logic.

**Sources:** [noisereduce/spectralgate/stationary.py:7-27]()

## Noise Profile Estimation

### Noise Sample Processing

The stationary algorithm requires a noise sample (`y_noise`) to establish the noise characteristics. This sample undergoes several preprocessing steps:

```mermaid
flowchart TD
    INPUT["y_noise Input"] --> VALIDATE["Validate Shape"]
    VALIDATE --> RESHAPE["Reshape to (#channels, #frames)"]
    RESHAPE --> COLLAPSE["Collapse to Single Channel\n(mean across channels)"]
    COLLAPSE --> CLIP{"clip_noise_stationary?"}
    CLIP -->|true| TRUNCATE["Truncate to chunk_size"]
    CLIP -->|false| CONTINUE["Use Full Sample"]
    TRUNCATE --> STFT_PROC["STFT Processing"]
    CONTINUE --> STFT_PROC
    
    STFT_PROC --> DB_CONVERT["Convert to dB Scale"]
    DB_CONVERT --> STATS["Calculate Statistics\n(mean_freq_noise, std_freq_noise)"]
    STATS --> THRESH["Generate noise_thresh"]
```

The noise sample processing involves:
1. **Shape validation**: Ensures proper dimensional structure [noisereduce/spectralgate/stationary.py:51-58]()
2. **Channel collapse**: Averages multi-channel noise to single channel [noisereduce/spectralgate/stationary.py:61]()
3. **Optional clipping**: Limits noise sample length if `clip_noise_stationary` is enabled [noisereduce/spectralgate/stationary.py:63-64]()

**Sources:** [noisereduce/spectralgate/stationary.py:47-65]()

### Statistical Threshold Calculation

The core of the stationary algorithm lies in computing fixed thresholds based on noise statistics:

| Parameter | Description | Calculation |
|-----------|-------------|-------------|
| `mean_freq_noise` | Mean amplitude per frequency bin | `np.mean(noise_stft_db, axis=1)` |
| `std_freq_noise` | Standard deviation per frequency bin | `np.std(noise_stft_db, axis=1)` |
| `noise_thresh` | Final threshold per frequency | `mean + std * n_std_thresh_stationary` |

```mermaid
flowchart LR
    NOISE_STFT["Noise STFT"] --> DB_CONV["_amp_to_db()"]
    DB_CONV --> MEAN_CALC["Calculate Mean\nper Frequency"]
    DB_CONV --> STD_CALC["Calculate Std Dev\nper Frequency"]
    
    MEAN_CALC --> THRESH_CALC["noise_thresh =\nmean + std * n_std_thresh"]
    STD_CALC --> THRESH_CALC
    PARAM["n_std_thresh_stationary"] --> THRESH_CALC
    
    THRESH_CALC --> FIXED_THRESH["Fixed Threshold Array"]
```

The `n_std_thresh_stationary` parameter controls the aggressiveness of noise reduction - higher values result in more conservative noise removal.

**Sources:** [noisereduce/spectralgate/stationary.py:67-81](), [noisereduce/spectralgate/utils.py:11-16]()

## Spectral Gating Processing

### Core Algorithm Implementation

The `spectral_gating_stationary` method implements the main processing logic:

```mermaid
flowchart TD
    CHUNK["Input Audio Chunk"] --> CHANNEL_LOOP["For Each Channel"]
    CHANNEL_LOOP --> STFT["Compute STFT"]
    STFT --> DB_CONVERT["Convert to dB"]
    DB_CONVERT --> THRESH_REPEAT["Repeat noise_thresh\nfor all time frames"]
    
    THRESH_REPEAT --> MASK_CREATE["sig_stft_db > db_thresh"]
    MASK_CREATE --> PROP_ADJUST["Apply prop_decrease\nmask = mask * prop + (1-prop)"]
    
    PROP_ADJUST --> SMOOTH_CHECK{"smooth_mask?"}
    SMOOTH_CHECK -->|true| SMOOTH_APPLY["Apply FFT Convolution\nSmoothing"]
    SMOOTH_CHECK -->|false| MASK_APPLY["Apply Mask to STFT"]
    SMOOTH_APPLY --> MASK_APPLY
    
    MASK_APPLY --> ISTFT["Inverse STFT"]
    ISTFT --> CHANNEL_RESULT["Denoised Channel"]
    CHANNEL_RESULT --> ALL_CHANNELS{"More Channels?"}
    ALL_CHANNELS -->|yes| CHANNEL_LOOP
    ALL_CHANNELS -->|no| OUTPUT["Denoised Audio Chunk"]
```

### Key Processing Steps

1. **Threshold Broadcasting**: The fixed `noise_thresh` is repeated across all time frames [noisereduce/spectralgate/stationary.py:99-103]()

2. **Binary Masking**: Creates a boolean mask where signal exceeds noise threshold [noisereduce/spectralgate/stationary.py:106]()

3. **Proportional Reduction**: Applies `prop_decrease` to avoid complete signal removal [noisereduce/spectralgate/stationary.py:108-110]()

4. **Optional Smoothing**: Applies frequency and time domain smoothing if enabled [noisereduce/spectralgate/stationary.py:112-114]()

**Sources:** [noisereduce/spectralgate/stationary.py:83-127]()

## Integration with Base Framework

### Method Override Implementation

```mermaid
classDiagram
    class SpectralGate {
        <<abstract>>
        +_do_filter(chunk)* : ndarray
        +filter() : ndarray
    }
    
    class SpectralGateStationary {
        +_do_filter(chunk) : ndarray
        +spectral_gating_stationary(chunk) : ndarray
    }
    
    SpectralGate <|-- SpectralGateStationary
    
    note for SpectralGateStationary "_do_filter() delegates to\nspectral_gating_stationary()"
```

The `SpectralGateStationary` class implements the abstract `_do_filter` method by delegating to its specific `spectral_gating_stationary` implementation:

```python
def _do_filter(self, chunk):
    """Do the actual filtering"""
    chunk_filtered = self.spectral_gating_stationary(chunk)
    return chunk_filtered
```

This design allows the base class to handle chunking, padding, and parallel processing while the stationary implementation focuses solely on the noise reduction algorithm.

**Sources:** [noisereduce/spectralgate/stationary.py:129-133]()

### Parameter Integration

The stationary-specific parameters integrate with the base class initialization:

| Parameter | Purpose | Default Handling |
|-----------|---------|------------------|
| `y_noise` | Noise sample for profile estimation | Falls back to `self.y` if None |
| `n_std_thresh_stationary` | Statistical threshold multiplier | Stored as instance variable |
| `clip_noise_stationary` | Whether to limit noise sample length | Applied during initialization |

**Sources:** [noisereduce/spectralgate/stationary.py:8-43]()

---

# Page: Non-Stationary Noise Reduction

# Non-Stationary Noise Reduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [noisereduce/spectralgate/nonstationary.py](noisereduce/spectralgate/nonstationary.py)
- [noisereduce/spectralgate/utils.py](noisereduce/spectralgate/utils.py)

</details>



## Purpose and Scope

This document covers the non-stationary noise reduction algorithm implemented in the `SpectralGateNonStationary` class. This algorithm is designed for noise that varies over time, using adaptive thresholding and time-smoothed noise estimation rather than a fixed noise profile. For information about stationary noise reduction with fixed noise characteristics, see [Stationary Noise Reduction](#4.2). For fundamental concepts shared across all algorithms, see [Spectral Gating Fundamentals](#4.1).

The non-stationary algorithm dynamically adapts to changing noise conditions by computing a time-smoothed representation of the signal and applying sigmoid-based masking with adaptive thresholds.

## Algorithm Overview

The non-stationary noise reduction algorithm operates on the principle that noise characteristics change over time, requiring adaptive estimation and filtering. Unlike the stationary approach that uses a fixed noise profile, this algorithm continuously estimates noise levels using exponential smoothing and applies soft masking through sigmoid functions.

### Core Algorithm Components

```mermaid
graph TB
    subgraph "SpectralGateNonStationary Class"
        INIT["__init__()<br/>Parameter Setup"]
        FILTER["_do_filter()<br/>Main Processing Entry"]
        SPECTRAL["spectral_gating_nonstationary()<br/>Core Algorithm"]
    end
    
    subgraph "Signal Processing Pipeline"
        STFT["stft()<br/>Time-Frequency Transform"]
        ABS["np.abs()<br/>Magnitude Computation"]
        SMOOTH["get_time_smoothed_representation()<br/>Adaptive Noise Estimation"]
        THRESH["Threshold Calculation<br/>sig_mult_above_thresh"]
    end
    
    subgraph "Masking Operations"
        SIGMOID["sigmoid()<br/>Soft Mask Generation"]
        CONV["fftconvolve()<br/>Mask Smoothing"]
        APPLY["Mask Application<br/>sig_stft * sig_mask"]
    end
    
    subgraph "Signal Reconstruction"
        ISTFT["istft()<br/>Time Domain Recovery"]
        OUTPUT["Denoised Signal Output"]
    end
    
    INIT --> FILTER
    FILTER --> SPECTRAL
    SPECTRAL --> STFT
    STFT --> ABS
    ABS --> SMOOTH
    ABS --> THRESH
    SMOOTH --> THRESH
    THRESH --> SIGMOID
    SIGMOID --> CONV
    CONV --> APPLY
    APPLY --> ISTFT
    ISTFT --> OUTPUT
```

Sources: [noisereduce/spectralgate/nonstationary.py:7-103]()

### Parameter Configuration

The non-stationary algorithm uses several key parameters that distinguish it from the stationary approach:

| Parameter | Purpose | Default Behavior |
|-----------|---------|------------------|
| `thresh_n_mult_nonstationary` | Threshold multiplier for adaptive masking | Controls sensitivity to signal variations |
| `sigmoid_slope_nonstationary` | Slope of sigmoid masking function | Determines mask transition smoothness |
| `time_constant_s` | Time constant for exponential smoothing | Controls adaptation rate to noise changes |
| `freq_mask_smooth_hz` | Frequency domain mask smoothing | Reduces spectral artifacts |
| `time_mask_smooth_ms` | Time domain mask smoothing | Reduces temporal artifacts |

Sources: [noisereduce/spectralgate/nonstationary.py:8-28]()

## Processing Pipeline

### Time-Smoothed Noise Estimation

```mermaid
flowchart TD
    subgraph "Input Processing"
        SIGNAL["Audio Signal Chunk"]
        STFT_OP["stft() Computation<br/>freq x time matrix"]
        MAG["np.abs(sig_stft)<br/>Magnitude Spectrogram"]
    end
    
    subgraph "Adaptive Noise Estimation"
        SMOOTH_FUNC["get_time_smoothed_representation()"]
        TIME_CONST["time_constant_s parameter"]
        FILTFILT["filtfilt() IIR smoothing"]
        SMOOTH_RESULT["sig_stft_smooth<br/>Time-varying noise estimate"]
    end
    
    subgraph "Threshold Computation"
        DIFF["abs_sig_stft - sig_stft_smooth"]
        RATIO["difference / sig_stft_smooth"]
        MULT_THRESH["sig_mult_above_thresh<br/>Signal excess ratio"]
    end
    
    SIGNAL --> STFT_OP
    STFT_OP --> MAG
    MAG --> SMOOTH_FUNC
    TIME_CONST --> SMOOTH_FUNC
    SMOOTH_FUNC --> FILTFILT
    FILTFILT --> SMOOTH_RESULT
    
    MAG --> DIFF
    SMOOTH_RESULT --> DIFF
    DIFF --> RATIO
    SMOOTH_RESULT --> RATIO
    RATIO --> MULT_THRESH
```

Sources: [noisereduce/spectralgate/nonstationary.py:51-70](), [noisereduce/spectralgate/nonstationary.py:106-115]()

The time-smoothed representation function implements an IIR low-pass filter using the equation:

```
b = (√(1 + 4*t_frames²) - 1) / (2*t_frames²)
```

Where `t_frames = time_constant_s * samplerate / hop_length`, providing exponential smoothing of the spectral magnitude over time.

### Sigmoid Masking Operation

```mermaid
flowchart LR
    subgraph "Mask Generation"
        THRESHOLD["sig_mult_above_thresh<br/>Signal excess values"]
        SIGMOID_PARAMS["thresh_n_mult_nonstationary<br/>sigmoid_slope_nonstationary"]
        SIGMOID_FUNC["sigmoid(x, shift, mult)<br/>1/(1 + exp(-(x+shift)*mult))"]
        SOFT_MASK["sig_mask<br/>Continuous values [0,1]"]
    end
    
    subgraph "Mask Refinement"
        SMOOTH_CHECK{"smooth_mask enabled?"}
        FFT_CONV["fftconvolve()<br/>Spatial smoothing"]
        PROP_ADJUST["mask * prop_decrease +<br/>(1 - prop_decrease)"]
        FINAL_MASK["Final adaptive mask"]
    end
    
    subgraph "Signal Application"
        MULTIPLY["sig_stft * sig_mask<br/>Masked spectrogram"]
        ISTFT_RECON["istft() reconstruction"]
        DENOISED["Denoised signal output"]
    end
    
    THRESHOLD --> SIGMOID_FUNC
    SIGMOID_PARAMS --> SIGMOID_FUNC
    SIGMOID_FUNC --> SOFT_MASK
    SOFT_MASK --> SMOOTH_CHECK
    SMOOTH_CHECK -->|Yes| FFT_CONV
    SMOOTH_CHECK -->|No| PROP_ADJUST
    FFT_CONV --> PROP_ADJUST
    PROP_ADJUST --> FINAL_MASK
    FINAL_MASK --> MULTIPLY
    MULTIPLY --> ISTFT_RECON
    ISTFT_RECON --> DENOISED
```

Sources: [noisereduce/spectralgate/nonstationary.py:71-97](), [noisereduce/spectralgate/utils.py:4-8]()

## Implementation Details

### Channel Processing Loop

The `spectral_gating_nonstationary` method processes each audio channel independently:

```mermaid
graph TD
    subgraph "Multi-Channel Processing"
        INPUT["chunk.shape channels"]
        LOOP["for ci, channel in enumerate(chunk)"]
        CHANNEL_PROC["Per-channel spectral_gating"]
        ACCUMULATE["denoised_channels[ci] = result"]
        OUTPUT["denoised_channels array"]
    end
    
    subgraph "Single Channel Pipeline"
        CH_STFT["stft(channel, nfft, noverlap, nperseg)"]
        CH_SMOOTH["get_time_smoothed_representation()"]
        CH_MASK["sigmoid masking pipeline"]
        CH_ISTFT["istft() reconstruction"]
    end
    
    INPUT --> LOOP
    LOOP --> CHANNEL_PROC
    CHANNEL_PROC --> CH_STFT
    CH_STFT --> CH_SMOOTH
    CH_SMOOTH --> CH_MASK
    CH_MASK --> CH_ISTFT
    CH_ISTFT --> ACCUMULATE
    ACCUMULATE --> OUTPUT
```

Sources: [noisereduce/spectralgate/nonstationary.py:49-96]()

### Key Algorithmic Differences from Stationary

| Aspect | Non-Stationary Approach | Stationary Approach |
|--------|------------------------|-------------------|
| Noise Estimation | Time-smoothed representation via IIR filter | Fixed noise profile from sample |
| Threshold Method | Adaptive based on local signal statistics | Static threshold from noise sample |
| Masking Function | Sigmoid for soft transitions | Hard binary or power-based masking |
| Adaptation | Continuous adaptation to signal changes | Fixed parameters throughout processing |

### Integration with Base Class

The `SpectralGateNonStationary` class inherits from `SpectralGate` and implements the abstract `_do_filter` method:

```mermaid
classDiagram
    class SpectralGate {
        <<abstract>>
        +__init__(common_parameters)
        +smooth_mask property
        +_smoothing_filter property
        +_do_filter(chunk)* abstract
    }
    
    class SpectralGateNonStationary {
        -_thresh_n_mult_nonstationary
        -_sigmoid_slope_nonstationary
        +__init__(specific_parameters)
        +spectral_gating_nonstationary(chunk)
        +_do_filter(chunk)
    }
    
    SpectralGate <|-- SpectralGateNonStationary
```

Sources: [noisereduce/spectralgate/nonstationary.py:7-103]()

The non-stationary implementation provides adaptive noise reduction suitable for environments where noise characteristics change over time, using sophisticated time-domain smoothing and sigmoid-based soft masking to achieve effective denoising while preserving signal quality.

---

# Page: PyTorch Implementation Details

# PyTorch Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [noisereduce/spectralgate/streamed_torch_gate.py](noisereduce/spectralgate/streamed_torch_gate.py)
- [noisereduce/torchgate/__init__.py](noisereduce/torchgate/__init__.py)
- [noisereduce/torchgate/torchgate.py](noisereduce/torchgate/torchgate.py)
- [noisereduce/torchgate/utils.py](noisereduce/torchgate/utils.py)

</details>



This document provides technical details about the PyTorch-based implementation of spectral gating in noisereduce. The PyTorch implementation offers GPU acceleration, tensor operations, and integration capabilities with neural network workflows while maintaining compatibility with the standard API.

For basic usage of the PyTorch integration, see [PyTorch Integration](#3.3). For examples of PyTorch usage patterns, see [PyTorch Integration Examples](#5.2).

## Architecture Overview

The PyTorch implementation consists of two primary components that work together to provide GPU-accelerated noise reduction:

### Core PyTorch Module Architecture

```mermaid
flowchart TD
    subgraph "PyTorch Implementation"
        TorchGate["TorchGate<br/>(torch.nn.Module)"]
        Utils["torchgate.utils<br/>(amp_to_db, temperature_sigmoid, linspace)"]
        StreamedTorchGate["StreamedTorchGate<br/>(SpectralGate)"]
    end
    
    subgraph "Integration Layer"
        SpectralGateBase["SpectralGate<br/>(Base Class)"]
        ReduceNoise["reduce_noise<br/>(Main API)"]
    end
    
    subgraph "PyTorch Operations"
        STFT["torch.stft<br/>(Spectral Transform)"]
        Conv1D["torch.nn.functional.conv1d<br/>(Time Smoothing)"]
        Conv2D["torch.nn.functional.conv2d<br/>(Mask Smoothing)"]
        ISTFT["torch.istft<br/>(Signal Reconstruction)"]
    end
    
    StreamedTorchGate --|"inherits"| SpectralGateBase
    StreamedTorchGate --|"uses"| TorchGate
    TorchGate --|"uses"| Utils
    TorchGate --|"calls"| STFT
    TorchGate --|"calls"| Conv1D
    TorchGate --|"calls"| Conv2D
    TorchGate --|"calls"| ISTFT
    ReduceNoise --|"use_torch=True"| StreamedTorchGate
```

**Sources:** [noisereduce/torchgate/torchgate.py:7-30](), [noisereduce/spectralgate/streamed_torch_gate.py:7-11](), [noisereduce/torchgate/__init__.py:1-12]()

### Device Management and Tensor Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        AudioNumpy["Audio (numpy.ndarray)"]
        NoiseNumpy["Noise (numpy.ndarray)"]
    end
    
    subgraph "Device Placement"
        DeviceSelection["torch.device<br/>(cuda/cpu)"]
        TensorConversion["torch.from_numpy<br/>(dtype conversion)"]
    end
    
    subgraph "GPU Processing"
        TorchGateForward["TorchGate.forward<br/>(batch processing)"]
        STFTComputation["torch.stft<br/>(GPU accelerated)"]
        MaskGeneration["_stationary_mask<br/>_nonstationary_mask"]
        SignalReconstruction["torch.istft<br/>(GPU accelerated)"]
    end
    
    subgraph "Output Processing"
        OutputTensor["Output (torch.Tensor)"]
        CPUConversion["tensor.cpu().detach().numpy()"]
        AudioOutput["Audio (numpy.ndarray)"]
    end
    
    AudioNumpy --> TensorConversion
    NoiseNumpy --> TensorConversion
    TensorConversion --> DeviceSelection
    DeviceSelection --> TorchGateForward
    TorchGateForward --> STFTComputation
    STFTComputation --> MaskGeneration
    MaskGeneration --> SignalReconstruction
    SignalReconstruction --> OutputTensor
    OutputTensor --> CPUConversion
    CPUConversion --> AudioOutput
```

**Sources:** [noisereduce/spectralgate/streamed_torch_gate.py:53-88](), [noisereduce/torchgate/torchgate.py:200-264]()

## TorchGate Module Implementation

The `TorchGate` class is implemented as a PyTorch `nn.Module` that encapsulates the entire spectral gating pipeline using tensor operations.

### Module Initialization and Parameters

The `TorchGate` module accepts comprehensive configuration parameters that control all aspects of the noise reduction process:

| Parameter Category | Key Parameters | Default Values |
|-------------------|----------------|----------------|
| **General** | `sr`, `nonstationary`, `prop_decrease` | `nonstationary=False`, `prop_decrease=1.0` |
| **STFT** | `n_fft`, `win_length`, `hop_length` | `n_fft=1024`, `win_length=None`, `hop_length=None` |
| **Stationary** | `n_std_thresh_stationary` | `1.5` |
| **Non-stationary** | `n_thresh_nonstationary`, `temp_coeff_nonstationary`, `n_movemean_nonstationary` | `1.3`, `0.1`, `20` |
| **Smoothing** | `freq_mask_smooth_hz`, `time_mask_smooth_ms` | `500`, `50` |

The initialization process includes validation and preparation of smoothing filters at [noisereduce/torchgate/torchgate.py:47-72]().

### Mask Generation Algorithms

#### Stationary Mask Implementation

The stationary mask generation uses statistical thresholding based on noise characteristics:

```mermaid
flowchart TD
    XDB["X_db<br/>(Log-magnitude spectrogram)"]
    XN["xn<br/>(Optional noise signal)"]
    
    subgraph "Noise Analysis"
        NoiseSTFT["torch.stft<br/>(Noise transform)"]
        StdMeanCalc["torch.std_mean<br/>(Statistics along frequency)"]
        ThresholdCalc["mean + std * n_std_thresh"]
    end
    
    subgraph "Mask Creation"
        BinaryMask["torch.gt<br/>(Binary thresholding)"]
    end
    
    XDB --> StdMeanCalc
    XN --> NoiseSTFT
    NoiseSTFT --> StdMeanCalc
    StdMeanCalc --> ThresholdCalc
    ThresholdCalc --> BinaryMask
    XDB --> BinaryMask
```

**Sources:** [noisereduce/torchgate/torchgate.py:127-165]()

#### Non-Stationary Mask Implementation

The non-stationary approach uses adaptive thresholding with temporal smoothing:

```mermaid
flowchart TD
    XABS["X_abs<br/>(Magnitude spectrogram)"]
    
    subgraph "Temporal Smoothing"
        Conv1DSmooth["torch.nn.functional.conv1d<br/>(Moving average)"]
        SmoothFilter["torch.ones(n_movemean)<br/>(Uniform kernel)"]
    end
    
    subgraph "Adaptive Thresholding"
        SlownessRatio["(X_abs - X_smoothed) / X_smoothed"]
        TempSigmoid["temperature_sigmoid<br/>(Soft thresholding)"]
    end
    
    XABS --> Conv1DSmooth
    SmoothFilter --> Conv1DSmooth
    XABS --> SlownessRatio
    Conv1DSmooth --> SlownessRatio
    SlownessRatio --> TempSigmoid
```

**Sources:** [noisereduce/torchgate/torchgate.py:168-198](), [noisereduce/torchgate/utils.py:27-39]()

### Signal Processing Pipeline

The forward pass implements the complete spectral gating pipeline using PyTorch operations:

1. **STFT Computation**: [noisereduce/torchgate/torchgate.py:223-232]()
2. **Mask Generation**: [noisereduce/torchgate/torchgate.py:235-238]()
3. **Mask Refinement**: [noisereduce/torchgate/torchgate.py:241-250]()
4. **Signal Reconstruction**: [noisereduce/torchgate/torchgate.py:255-262]()

### Mask Smoothing Filter Generation

The module generates 2D smoothing filters for frequency and time domain mask refinement:

```mermaid
flowchart LR
    subgraph "Filter Generation"
        FreqHz["freq_mask_smooth_hz"]
        TimeMs["time_mask_smooth_ms"]
        FreqBins["n_grad_freq<br/>(Hz to bins)"]
        TimeBins["n_grad_time<br/>(ms to frames)"]
    end
    
    subgraph "Filter Construction"
        FreqKernel["v_f = linspace triangular"]
        TimeKernel["v_t = linspace triangular"]
        OuterProduct["torch.outer(v_f, v_t)"]
        Normalization["filter / filter.sum()"]
    end
    
    FreqHz --> FreqBins
    TimeMs --> TimeBins
    FreqBins --> FreqKernel
    TimeBins --> TimeKernel
    FreqKernel --> OuterProduct
    TimeKernel --> OuterProduct
    OuterProduct --> Normalization
```

**Sources:** [noisereduce/torchgate/torchgate.py:74-124]()

## StreamedTorchGate Integration

The `StreamedTorchGate` class provides integration between the standard noisereduce API and the PyTorch implementation, handling chunked processing and device management.

### Parameter Mapping and Device Setup

The integration layer maps standard API parameters to PyTorch equivalents and manages device placement:

| API Parameter | TorchGate Parameter | Conversion |
|--------------|-------------------|------------|
| `stationary` | `nonstationary` | `not stationary` |
| `thresh_n_mult_nonstationary` | `n_thresh_nonstationary` | Direct mapping |
| `sigmoid_slope_nonstationary` | `temp_coeff_nonstationary` | `1 / sigmoid_slope` |
| `time_constant_s` | `n_movemean_nonstationary` | `int(time_constant_s / hop_length * sr)` |

**Sources:** [noisereduce/spectralgate/streamed_torch_gate.py:66-79]()

### Chunked Processing Implementation

The `_do_filter` method handles tensor conversion and GPU processing for each chunk:

```mermaid
flowchart TD
    ChunkInput["chunk<br/>(numpy.ndarray)"]
    TensorCheck["type(chunk) check"]
    TensorConvert["torch.from_numpy<br/>to(device)"]
    TorchGateProcess["self.tg(x=chunk, xn=y_noise)"]
    CPUConvert["tensor.cpu().detach().numpy()"]
    ChunkOutput["chunk_filtered<br/>(numpy.ndarray)"]
    
    ChunkInput --> TensorCheck
    TensorCheck --> TensorConvert
    TensorConvert --> TorchGateProcess
    TorchGateProcess --> CPUConvert
    CPUConvert --> ChunkOutput
```

**Sources:** [noisereduce/spectralgate/streamed_torch_gate.py:81-87]()

## PyTorch Utility Functions

The torchgate utilities provide essential tensor operations optimized for the spectral gating algorithms.

### Amplitude to Decibel Conversion

The `amp_to_db` function provides numerically stable conversion with dynamic range limiting:

- **Logarithmic conversion**: `20 * torch.log10(x.abs() + eps)`
- **Dynamic range clipping**: `torch.max(x_db, x_db.max() - top_db)`

**Sources:** [noisereduce/torchgate/utils.py:6-23]()

### Temperature-Scaled Sigmoid

The `temperature_sigmoid` function implements soft thresholding for non-stationary masking:

- **Formula**: `torch.sigmoid((x - x0) / temp_coeff)`
- **Parameters**: `x0` (threshold), `temp_coeff` (slope control)

**Sources:** [noisereduce/torchgate/utils.py:27-39]()

### Enhanced Linspace Function

The `linspace` utility extends PyTorch's linspace with endpoint control for filter generation:

**Sources:** [noisereduce/torchgate/utils.py:43-66]()

## Performance Considerations

The PyTorch implementation offers several performance advantages:

1. **GPU Acceleration**: All tensor operations can leverage CUDA when available
2. **Batch Processing**: The `forward` method accepts batched input tensors
3. **Memory Efficiency**: Uses PyTorch's memory management and gradient-free operations
4. **Vectorized Operations**: Replaces loops with tensor operations for better performance

The device selection logic automatically falls back to CPU when CUDA is unavailable: [noisereduce/spectralgate/streamed_torch_gate.py:53]().

**Sources:** [noisereduce/torchgate/torchgate.py:31](), [noisereduce/spectralgate/streamed_torch_gate.py:53]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [noisereduce/plotting.py](noisereduce/plotting.py)
- [notebooks/1.0-test-noise-reduction.ipynb](notebooks/1.0-test-noise-reduction.ipynb)
- [test_reduction.py](test_reduction.py)

</details>



This page provides practical examples and step-by-step tutorials demonstrating real-world usage of the noisereduce library. The examples cover basic noise reduction workflows, algorithm selection, PyTorch integration, and visualization techniques using actual code from the repository.

For detailed API documentation, see [Core API Reference](#3.1). For algorithm implementation details, see [Algorithm Reference](#4). For PyTorch-specific technical details, see [PyTorch Integration](#3.3).

## Basic Noise Reduction Workflow

The fundamental workflow for noise reduction involves loading audio data, optionally providing a noise sample, and applying the `reduce_noise` function. The following diagram illustrates the typical execution flow:

**Basic Usage Flow with Code Entities**

```mermaid
flowchart TD
    User["User"] --> LoadAudio["Load Audio Data"]
    LoadAudio --> WavFile["wavfile.read()"]
    WavFile --> AudioData["rate, data"]
    
    AudioData --> AddNoise["Optional: Add/Generate Noise"]
    AddNoise --> BandNoise["band_limited_noise()"]
    BandNoise --> NoisyAudio["audio_clip_band_limited"]
    
    NoisyAudio --> ChooseAlgorithm{"Choose Algorithm"}
    ChooseAlgorithm -->|"stationary=True"| StatAlg["nr.reduce_noise(stationary=True)"]
    ChooseAlgorithm -->|"stationary=False"| NonStatAlg["nr.reduce_noise(stationary=False)"]
    ChooseAlgorithm -->|"use_torch=True"| TorchAlg["nr.reduce_noise(use_torch=True)"]
    
    StatAlg --> CleanAudio["Denoised Audio Output"]
    NonStatAlg --> CleanAudio
    TorchAlg --> CleanAudio
    
    CleanAudio --> OptionalViz["Optional: Visualization"]
    OptionalViz --> PlotSpec["plot_spectrogram()"]
    OptionalViz --> PlotSteps["plot_reduction_steps()"]
```

Sources: [notebooks/1.0-test-noise-reduction.ipynb:77-111](), [test_reduction.py:6-19](), [noisereduce/plotting.py:5-18]()

## Stationary Noise Reduction Examples

Stationary noise reduction is suitable for consistent background noise. Here are the key usage patterns:

### With Noise Reference Sample

This approach provides a reference noise sample to improve noise estimation:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `y` | `audio_clip_band_limited` | Main audio signal |
| `sr` | `rate` | Sample rate |
| `y_noise` | `noise_clip` | Reference noise sample |
| `stationary` | `True` | Use stationary algorithm |

The implementation can be found in the test function `test_reduce_generated_noise_stationary_with_noise_clip()` which demonstrates loading a WAV file, generating band-limited noise, and applying reduction.

Sources: [test_reduction.py:6-19]()

### Without Noise Reference Sample

When no reference noise is available, the algorithm estimates noise from the input signal:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `y` | `audio_clip_band_limited` | Main audio signal |
| `sr` | `rate` | Sample rate |
| `stationary` | `True` | Use stationary algorithm |

Sources: [test_reduction.py:22-33]()

## Non-Stationary Noise Reduction Examples

Non-stationary noise reduction adapts to time-varying noise characteristics. The key difference is setting `stationary=False`:

**Non-Stationary Processing Flow**

```mermaid
flowchart LR
    Input["Input Audio"] --> STFT["STFT Analysis"]
    STFT --> Adaptive["Adaptive Thresholding"]
    Adaptive --> TimSmooth["Time Smoothing"]
    TimSmooth --> SigMask["Sigmoid Masking"]
    SigMask --> ISTFT["ISTFT Reconstruction"]
    ISTFT --> Output["Clean Audio"]
    
    subgraph "Code Functions"
        ReduceNoise["nr.reduce_noise(stationary=False)"]
        SpectralGate["SpectralGateNonStationary"]
    end
```

The basic usage pattern remains the same but with `stationary=False` parameter:

```python
nr.reduce_noise(y=audio_clip_band_limited, sr=rate, stationary=False)
```

Sources: [test_reduction.py:36-47]()

## Chunked Processing Examples

For large audio files, chunked processing prevents memory issues and enables parallel processing:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `chunk_size` | `30000` | Samples per chunk |
| `stationary` | `False` | Algorithm type |

The chunking mechanism automatically splits the audio into manageable segments and processes them sequentially.

Sources: [test_reduction.py:50-61]()

## PyTorch Integration Examples

PyTorch backend provides GPU acceleration and neural network integration capabilities:

**PyTorch Processing Architecture**

```mermaid
flowchart TD
    AudioInput["Audio Input"] --> TorchGate["TorchGate Module"]
    TorchGate --> DeviceSelect{"Device Selection"}
    
    DeviceSelect -->|"device='cpu'"| CPUProc["CPU Processing"]
    DeviceSelect -->|"device='cuda'"| GPUProc["GPU Processing"]
    
    CPUProc --> TorchOps["PyTorch Operations"]
    GPUProc --> TorchOps
    
    TorchOps --> StreamProc["StreamedTorchGate"]
    StreamProc --> TensorOut["Tensor Output"]
    TensorOut --> AudioOut["Audio Output"]
    
    subgraph "Code Entities"
        ReduceFunc["nr.reduce_noise(use_torch=True)"]
        TorchGateClass["TorchGate"]
        StreamedClass["StreamedTorchGate"]
    end
```

### CPU PyTorch Processing

For CPU-based PyTorch processing with stationary algorithm:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `use_torch` | `True` | Enable PyTorch backend |
| `device` | `'cpu'` | Force CPU processing |
| `stationary` | `True` | Algorithm type |
| `chunk_size` | `30000` | Chunk size for processing |

Sources: [test_reduction.py:64-75]()

### Non-Stationary PyTorch Processing

The PyTorch backend also supports non-stationary algorithms:

```python
nr.reduce_noise(
    y=audio_clip_band_limited, 
    sr=rate, 
    stationary=False, 
    use_torch=True, 
    device='cpu'
)
```

Sources: [test_reduction.py:92-103]()

## Visualization Examples

The plotting module provides comprehensive visualization capabilities for analyzing noise reduction results:

**Visualization Pipeline**

```mermaid
flowchart LR
    AudioData["Audio Data"] --> STFT["STFT Analysis"]
    STFT --> Spectrograms["Spectrograms"]
    
    NoiseAnalysis["Noise Analysis"] --> Stats["Statistics"]
    Stats --> Threshold["Thresholds"]
    
    Spectrograms --> PlotSpec["plot_spectrogram()"]
    Stats --> PlotStats["plot_statistics_and_filter()"]
    
    AllSteps["All Processing Steps"] --> PlotReduce["plot_reduction_steps()"]
    
    PlotSpec --> Visualization["Final Visualization"]
    PlotStats --> Visualization
    PlotReduce --> Visualization
```

### Spectrogram Visualization

The `plot_spectrogram()` function displays time-frequency representations:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `signal` | array | Spectrogram data |
| `title` | string | Plot title |

Key features:
- 20x4 figure size for detailed analysis
- Custom colormap (`plt.cm.afmhot`)
- Automatic scaling based on signal amplitude

Sources: [noisereduce/plotting.py:5-18]()

### Noise Statistics Visualization

The `plot_statistics_and_filter()` function shows noise analysis results:

| Component | Description |
|-----------|-------------|
| Mean noise power | Average noise level per frequency |
| Standard deviation | Noise variability |
| Noise threshold | Computed threshold values |
| Smoothing filter | Mask smoothing kernel |

Sources: [noisereduce/plotting.py:21-41]()

### Complete Reduction Steps

The `plot_reduction_steps()` function provides comprehensive visualization of the entire noise reduction process:

```python
plot_reduction_steps(
    noise_stft_db,      # Original noise spectrogram
    mean_freq_noise,    # Noise statistics
    std_freq_noise,     # Noise variability
    noise_thresh,       # Computed thresholds
    smoothing_filter,   # Smoothing kernel
    sig_stft_db,        # Signal spectrogram
    sig_mask,           # Applied mask
    recovered_spec      # Final result
)
```

Sources: [noisereduce/plotting.py:44-61]()

## Noise Generation for Testing

The library includes utilities for generating test noise:

**Test Noise Generation Flow**

```mermaid
flowchart LR
    Params["Parameters"] --> BandNoise["band_limited_noise()"]
    BandNoise --> NoiseSignal["Generated Noise"]
    
    subgraph "Parameters"
        MinFreq["min_freq=2000"]
        MaxFreq["max_freq=12000"]
        Samples["samples=len(data)"]
        SampleRate["samplerate=rate"]
    end
    
    NoiseSignal --> AddToAudio["Add to Clean Audio"]
    AddToAudio --> NoisyAudio["Noisy Test Audio"]
```

The `band_limited_noise()` function creates controlled noise for testing different scenarios. All test functions use consistent parameters:
- Frequency range: 2000-12000 Hz
- Amplitude multiplier: 10x
- Duration: Full audio length

Sources: [test_reduction.py:13-14](), [test_reduction.py:28-29](), [test_reduction.py:56-57]()

## Jupyter Notebook Integration

The example notebook demonstrates interactive usage patterns:

| Section | Purpose |
|---------|---------|
| Environment setup | Auto-reload and package installation |
| Data loading | URL-based audio loading with `soundfile` |
| Noise addition | Synthetic noise generation |
| Processing | Multiple algorithm comparisons |
| Visualization | Interactive result analysis |

The notebook supports both local development and Google Colab environments through automatic package installation detection.

Sources: [notebooks/1.0-test-noise-reduction.ipynb:13-86]()

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/fish.wav](assets/fish.wav)
- [noisereduce/plotting.py](noisereduce/plotting.py)
- [notebooks/1.0-test-noise-reduction.ipynb](notebooks/1.0-test-noise-reduction.ipynb)
- [test_reduction.py](test_reduction.py)

</details>



This document provides step-by-step examples demonstrating common noise reduction tasks using noisereduce. It covers audio loading, basic algorithm usage, parameter selection, and result visualization for typical workflows.

For advanced PyTorch integration patterns and GPU acceleration, see [PyTorch Integration Examples](#5.2). For detailed algorithm selection guidance, see [Algorithm Selection Guide](#3.2). For complete API reference, see [Core API Reference](#3.1).

## Basic Workflow Overview

The standard noisereduce workflow follows a simple pattern: load audio data, optionally provide a noise sample, and apply the appropriate noise reduction algorithm.

```mermaid
flowchart TD
    INPUT["Audio Data Loading"] --> NOISE_SAMPLE{"Noise Sample Available?"}
    NOISE_SAMPLE -->|Yes| STAT_WITH["reduce_noise with y_noise"]
    NOISE_SAMPLE -->|No| ALGORITHM{"Algorithm Choice"}
    
    ALGORITHM -->|"Consistent noise"| STAT_WITHOUT["reduce_noise stationary=True"]
    ALGORITHM -->|"Varying noise"| NONSTAT["reduce_noise stationary=False"]
    
    STAT_WITH --> OUTPUT["Enhanced Audio Output"]
    STAT_WITHOUT --> OUTPUT
    NONSTAT --> OUTPUT
    
    OUTPUT --> VIZ["plot_spectrogram visualization"]
```

**Basic Usage Pattern Mapping**
```mermaid
graph LR
    subgraph "Code Functions"
        reduce_noise["reduce_noise()"]
        plot_spectrogram["plot_spectrogram()"]
        band_limited_noise["band_limited_noise()"]
    end
    
    subgraph "Core Parameters"
        y_param["y: audio signal"]
        sr_param["sr: sample rate"]
        y_noise_param["y_noise: noise sample"]
        stationary_param["stationary: True/False"]
    end
    
    reduce_noise --> y_param
    reduce_noise --> sr_param
    reduce_noise --> y_noise_param
    reduce_noise --> stationary_param
```

Sources: [notebooks/1.0-test-noise-reduction.ipynb:77-86](), [test_reduction.py:6-19](), [noisereduce/plotting.py:5-18]()

## Loading Audio Data

### From File

The most common approach uses `scipy.io.wavfile` or `soundfile` to load audio data:

```python
# Using scipy (shown in test files)
from scipy.io import wavfile
rate, data = wavfile.read("assets/fish.wav")

# Using soundfile (shown in notebook)
import soundfile as sf
data, rate = sf.read("audio_file.wav")
```

### From URL (Notebook Example)

For web-based audio sources, the notebook demonstrates streaming from URLs:

```python
import urllib.request
import io
url = "https://raw.githubusercontent.com/timsainb/noisereduce/master/assets/fish.wav"
response = urllib.request.urlopen(url)
data, rate = sf.read(io.BytesIO(response.read()))
```

Sources: [notebooks/1.0-test-noise-reduction.ipynb:107-111](), [test_reduction.py:8-9]()

## Stationary Noise Reduction

### With Dedicated Noise Sample

When you have a clean noise sample, use it for more accurate noise profiling:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `y` | Noisy audio signal | `audio_clip_band_limited` |
| `sr` | Sample rate | `rate` |
| `y_noise` | Clean noise sample | `noise_clip` |
| `stationary` | Algorithm type | `True` |

```python
# Extract noise sample (first 2 seconds)
noise_len = 2  # seconds
noise_clip = noise[:rate * noise_len]

# Apply reduction
reduced_audio = nr.reduce_noise(
    y=audio_clip_band_limited, 
    sr=rate, 
    y_noise=noise_clip, 
    stationary=True
)
```

Sources: [test_reduction.py:6-19]()

### Without Dedicated Noise Sample

For automatic noise estimation from the signal itself:

```python
reduced_audio = nr.reduce_noise(
    y=audio_clip_band_limited, 
    sr=rate, 
    stationary=True
)
```

The algorithm automatically estimates noise characteristics from quiet portions of the audio.

Sources: [test_reduction.py:22-33]()

## Non-Stationary Noise Reduction

For time-varying noise patterns, use the adaptive algorithm:

```python
reduced_audio = nr.reduce_noise(
    y=audio_clip_band_limited, 
    sr=rate, 
    stationary=False
)
```

This approach works better for:
- Background chatter
- Traffic noise
- Environmental sounds that change over time

Sources: [test_reduction.py:36-47]()

## Chunked Processing

For large audio files or memory-constrained environments, process audio in chunks:

```python
reduced_audio = nr.reduce_noise(
    y=audio_clip_band_limited, 
    sr=rate, 
    stationary=False, 
    chunk_size=30000
)
```

**Chunking Strategy**
```mermaid
flowchart LR
    LARGE_AUDIO["Large Audio Signal"] --> CHUNKER["chunk_size parameter"]
    CHUNKER --> CHUNK1["Chunk 1: samples 0-30000"]
    CHUNKER --> CHUNK2["Chunk 2: samples 30000-60000"]
    CHUNKER --> CHUNKN["Chunk N: remaining samples"]
    
    CHUNK1 --> PROCESS["reduce_noise processing"]
    CHUNK2 --> PROCESS
    CHUNKN --> PROCESS
    
    PROCESS --> RECOMBINE["Recombined Output"]
```

Sources: [test_reduction.py:50-61]()

## GPU Acceleration with PyTorch

### CPU Processing

```python
reduced_audio = nr.reduce_noise(
    y=audio_clip_band_limited, 
    sr=rate, 
    stationary=True, 
    chunk_size=30000, 
    use_torch=True, 
    device='cpu'
)
```

### GPU Processing (when available)

```python
reduced_audio = nr.reduce_noise(
    y=audio_clip_band_limited, 
    sr=rate, 
    stationary=True, 
    chunk_size=30000, 
    use_torch=True, 
    device='cuda'
)
```

Sources: [test_reduction.py:64-75](), [test_reduction.py:92-103]()

## Generating Test Data

For testing and demonstration purposes, create synthetic noisy audio:

```python
from noisereduce.generate_noise import band_limited_noise

# Generate band-limited noise
noise = band_limited_noise(
    min_freq=2000, 
    max_freq=12000, 
    samples=len(data), 
    samplerate=rate
) * 10

# Add to clean audio
audio_clip_band_limited = data + noise
```

Sources: [test_reduction.py:13-14](), [test_reduction.py:28-29]()

## Visualization

### Basic Spectrogram Plotting

```python
from noisereduce.plotting import plot_spectrogram

# Visualize before and after
plot_spectrogram(original_signal, title="Original Audio")
plot_spectrogram(reduced_signal, title="Noise Reduced Audio")
```

### Complete Reduction Analysis

```python
from noisereduce.plotting import plot_reduction_steps

plot_reduction_steps(
    noise_stft_db,
    mean_freq_noise,
    std_freq_noise,
    noise_thresh,
    smoothing_filter,
    sig_stft_db,
    sig_mask,
    recovered_spec
)
```

**Visualization Pipeline**
```mermaid
flowchart TD
    SIGNAL["Audio Signal"] --> STFT["STFT Analysis"]
    STFT --> NOISE_STATS["Noise Statistics"]
    STFT --> MASK["Mask Generation"]
    
    NOISE_STATS --> plot_statistics_and_filter
    MASK --> plot_spectrogram
    STFT --> plot_spectrogram
    
    plot_statistics_and_filter --> DISPLAY["Visual Analysis"]
    plot_spectrogram --> DISPLAY
```

Sources: [noisereduce/plotting.py:5-18](), [noisereduce/plotting.py:44-61]()

## Common Parameter Combinations

| Use Case | `stationary` | `y_noise` | `chunk_size` | `use_torch` |
|----------|-------------|-----------|--------------|-------------|
| Simple background hum | `True` | Optional | Default | `False` |
| Varying environmental noise | `False` | Not used | Default | `False` |
| Large files (memory limited) | Either | Optional | `30000` | `False` |
| GPU acceleration | Either | Optional | `30000` | `True` |
| Real-time processing | `True` | Required | Small (e.g., `1024`) | `True` |

Sources: [test_reduction.py:1-117](), [notebooks/1.0-test-noise-reduction.ipynb:77-86]()

## Error Handling and Validation

Before processing, validate your audio data:

```python
# Check data format
assert len(data.shape) == 1, "Audio must be mono"
assert rate > 0, "Sample rate must be positive"
assert len(data) > rate, "Audio too short for processing"
```

Common issues:
- Stereo audio (convert to mono first)
- Incorrect sample rate specification
- Audio data dtype mismatches

Sources: [notebooks/1.0-test-noise-reduction.ipynb:77-86]()

---

# Page: PyTorch Integration Examples

# PyTorch Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/2.0-test-noisereduce-pytorch.ipynb](notebooks/2.0-test-noisereduce-pytorch.ipynb)
- [notebooks/3.0-torchgate-as-nn-module.ipynb](notebooks/3.0-torchgate-as-nn-module.ipynb)

</details>



This document provides advanced examples demonstrating how to use the `TorchGate` module for GPU acceleration, neural network integration, and batch processing scenarios. The examples show practical implementations of PyTorch-native noise reduction workflows.

For basic API usage patterns, see [Core API Reference](#3.1). For understanding the underlying PyTorch implementation details, see [PyTorch Implementation Details](#4.4).

## TorchGate as Neural Network Module

The `TorchGate` class can be used directly as a PyTorch `nn.Module`, enabling seamless integration into neural network architectures and training pipelines.

### Basic Module Instantiation

```mermaid
flowchart TD
    DEVICE["torch.device()"] --> TG_INIT["TorchGate(sr=8000, nonstationary=True)"]
    TG_INIT --> TO_DEVICE[".to(device)"]
    TO_DEVICE --> TG_INSTANCE["TorchGate Module Instance"]
    
    AUDIO_TENSOR["Audio Tensor (batch_size, samples)"] --> TG_INSTANCE
    TG_INSTANCE --> ENHANCED["Enhanced Audio Tensor"]
    
    TG_INSTANCE --> PARAMS["Learnable Parameters"]
    PARAMS --> GRAD["Gradient Computation"]
```

**TorchGate Module Integration Pattern**

The [notebooks/3.0-torchgate-as-nn-module.ipynb:67-77]() demonstrates the basic pattern for using `TorchGate` as a neural network module:

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| Module Class | `TorchGate` | Main PyTorch module for noise reduction |
| Device Selection | `torch.device("cuda")` | GPU/CPU computation backend |
| Module Initialization | `TG(sr=8000, nonstationary=True)` | Configure sample rate and algorithm type |
| Device Assignment | `.to(device)` | Move module to target compute device |

Sources: [notebooks/3.0-torchgate-as-nn-module.ipynb:67-77]()

### Batch Processing Capabilities

The `TorchGate` module supports batch processing of audio tensors, enabling efficient processing of multiple audio samples simultaneously.

```mermaid
flowchart LR
    BATCH_INPUT["Batch Input<br/>(batch_size, audio_length)"] --> TG_MODULE["TorchGate Module"]
    TG_MODULE --> SPECTRAL["Spectral Processing<br/>STFT Operations"]
    SPECTRAL --> MASKING["Noise Masking<br/>Threshold Application"]
    MASKING --> RECONSTRUCTION["Signal Reconstruction<br/>ISTFT Operations"]
    RECONSTRUCTION --> BATCH_OUTPUT["Batch Output<br/>(batch_size, audio_length)"]
    
    subgraph "GPU Operations"
        SPECTRAL
        MASKING
        RECONSTRUCTION
    end
```

**Batch Processing Data Flow**

The example shows processing of a 3-sample batch with 32,000 samples each: [notebooks/3.0-torchgate-as-nn-module.ipynb:75-76]()

| Tensor Property | Configuration | Description |
|----------------|---------------|-------------|
| Input Shape | `(3, 32000)` | 3 audio samples, 32k samples each |
| Device | `device=device` | GPU or CPU tensor allocation |
| Processing | `tg(noisy_speech)` | Forward pass through TorchGate |
| Output Shape | `(3, 32000)` | Enhanced audio with same dimensions |

Sources: [notebooks/3.0-torchgate-as-nn-module.ipynb:75-76]()

## GPU Acceleration Setup

Device management is crucial for leveraging GPU acceleration in PyTorch workflows.

### Device Detection and Assignment

```mermaid
graph TD
    CUDA_CHECK["torch.cuda.is_available()"] --> DEVICE_BRANCH{CUDA Available?}
    DEVICE_BRANCH -->|Yes| CUDA_DEVICE["torch.device('cuda')"]
    DEVICE_BRANCH -->|No| CPU_DEVICE["torch.device('cpu')"]
    
    CUDA_DEVICE --> TG_CUDA["TorchGate.to(cuda)"]
    CPU_DEVICE --> TG_CPU["TorchGate.to(cpu)"]
    
    TG_CUDA --> GPU_PROCESSING["GPU-Accelerated Processing"]
    TG_CPU --> CPU_PROCESSING["CPU Processing"]
```

**Device Configuration Pattern**

The device selection pattern shown in [notebooks/3.0-torchgate-as-nn-module.ipynb:69]() provides automatic fallback to CPU when CUDA is unavailable:

| Code Component | Function | Fallback Behavior |
|----------------|----------|-------------------|
| `torch.cuda.is_available()` | CUDA detection | Returns boolean availability |
| `torch.device("cuda")` | GPU device creation | Primary choice for acceleration |
| `torch.device("cpu")` | CPU device creation | Fallback for compatibility |

Sources: [notebooks/3.0-torchgate-as-nn-module.ipynb:69]()

## Neural Network Integration Patterns

The `TorchGate` module can be integrated into larger neural network architectures for end-to-end training scenarios.

### Module Composition

```mermaid
flowchart TD
    INPUT["Raw Audio Input"] --> PREPROCESSING["Preprocessing Layers"]
    PREPROCESSING --> TORCHGATE["TorchGate Module<br/>Noise Reduction"]
    TORCHGATE --> POSTPROCESSING["Post-processing Layers"]
    POSTPROCESSING --> OUTPUT["Enhanced Audio Output"]
    
    subgraph "Learnable Components"
        PREPROCESSING
        TORCHGATE
        POSTPROCESSING
    end
    
    LOSS["Loss Function"] --> GRADIENTS["Gradient Computation"]
    GRADIENTS --> PREPROCESSING
    GRADIENTS --> TORCHGATE
    GRADIENTS --> POSTPROCESSING
```

**Neural Network Integration Architecture**

| Integration Layer | Module Type | Gradient Flow |
|-------------------|-------------|---------------|
| Preprocessing | Custom `nn.Module` | Learnable parameters |
| Noise Reduction | `TorchGate` | Spectral gating operations |
| Post-processing | Custom `nn.Module` | Learnable parameters |

The module supports gradient computation and can be trained end-to-end as part of larger neural architectures.

Sources: [notebooks/3.0-torchgate-as-nn-module.ipynb:72]()

## Configuration Parameters

The `TorchGate` module accepts various configuration parameters that control the noise reduction behavior.

### Algorithm Configuration

| Parameter | Example Value | Description |
|-----------|---------------|-------------|
| `sr` | `8000` | Sample rate of input audio |
| `nonstationary` | `True` | Enable adaptive noise reduction |
| Device Assignment | `.to(device)` | GPU/CPU computation target |

The [notebooks/3.0-torchgate-as-nn-module.ipynb:72]() example shows configuration for 8kHz audio with non-stationary noise characteristics.

Sources: [notebooks/3.0-torchgate-as-nn-module.ipynb:72]()

## Error Handling and Warnings

The PyTorch implementation may generate warnings during certain operations, particularly related to convolution padding operations.

### Common Warning Messages

The notebook shows a typical warning: [notebooks/3.0-torchgate-as-nn-module.ipynb:62-63]()

```
UserWarning: Using padding='same' with even kernel lengths and odd dilation may require a zero-padded copy
```

This warning indicates internal PyTorch behavior and does not affect the functionality of the noise reduction process.

Sources: [notebooks/3.0-torchgate-as-nn-module.ipynb:62-63]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.travis.yml](.travis.yml)
- [test_reduction.py](test_reduction.py)

</details>



This document provides a comprehensive guide for developers contributing to the noisereduce library. It covers the development workflow, testing framework, continuous integration setup, and code quality standards. This guide is intended for maintainers and contributors who need to understand the development infrastructure and processes.

For detailed information about specific development subsystems, see [Testing Framework](#6.1), [CI/CD Pipeline](#6.2), and [Package Architecture](#6.3). For usage documentation, refer to the [User Guide](#3).

## Development Workflow Overview

The noisereduce project follows a standard open-source development workflow with automated testing and quality assurance. The development process centers around three main components: local testing, continuous integration, and package management.

### Development Environment Setup

Development requires Python 3.6+ with dependencies managed through `requirements.txt`. The project supports multiple Python versions (3.8, 3.9, 3.10) as defined in the CI configuration. Contributors should install dependencies and run tests locally before submitting changes.

```mermaid
flowchart TD
    DEV["Developer Environment"] --> DEPS["Install Dependencies<br/>requirements.txt"]
    DEPS --> LOCAL["Local Testing<br/>pytest"]
    LOCAL --> COMMIT["Code Changes<br/>Git Commit"]
    COMMIT --> PR["Pull Request<br/>GitHub"]
    PR --> CI["Automated Testing<br/>GitHub Actions + Travis CI"]
    CI --> MERGE["Merge to Master"]
    
    LOCAL --> COV["Coverage Analysis<br/>pytest --cov"]
    CI --> LINT["Code Linting<br/>flake8"]
    CI --> MULTI["Multi-Version Testing<br/>Python 3.8, 3.9, 3.10"]
    
    MERGE --> DEPLOY["Package Deployment<br/>PyPI Distribution"]
```

**Development Workflow Components**

Sources: [.github/workflows/python-package.yml:1-41](), [.travis.yml:1-12]()

## Testing Framework Architecture

The testing system validates all core noise reduction algorithms across different configurations and backends. Tests are organized around functional scenarios rather than implementation details, ensuring comprehensive coverage of user-facing functionality.

### Test Structure and Organization

```mermaid
flowchart LR
    subgraph "Test Categories"
        STAT_TESTS["Stationary Algorithm Tests"]
        NONSTAT_TESTS["Non-Stationary Algorithm Tests"]
        TORCH_TESTS["PyTorch Backend Tests"]
        BATCH_TESTS["Chunked Processing Tests"]
    end
    
    subgraph "Test Functions"
        STAT_TESTS --> test_reduce_generated_noise_stationary_with_noise_clip
        STAT_TESTS --> test_reduce_generated_noise_stationary_without_noise_clip
        NONSTAT_TESTS --> test_reduce_generated_noise_nonstationary
        BATCH_TESTS --> test_reduce_generated_noise_batches
        TORCH_TESTS --> test_reduce_torch_cpu_stationary
        TORCH_TESTS --> test_reduce_torch_cpu_non_stationary
    end
    
    subgraph "Test Data Pipeline"
        ASSETS["assets/fish.wav<br/>Test Audio File"]
        NOISE_GEN["band_limited_noise<br/>Synthetic Noise Generation"]
        SCIPY["scipy.io.wavfile<br/>Audio Loading"]
    end
    
    ASSETS --> SCIPY
    NOISE_GEN --> test_reduce_generated_noise_stationary_with_noise_clip
    SCIPY --> test_reduce_generated_noise_stationary_with_noise_clip
```

**Test Function Coverage Matrix**

| Test Function | Algorithm | Backend | Noise Source | Chunking |
|---------------|-----------|---------|--------------|----------|
| `test_reduce_generated_noise_stationary_with_noise_clip` | Stationary | NumPy | Provided clip | No |
| `test_reduce_generated_noise_stationary_without_noise_clip` | Stationary | NumPy | Auto-detected | No |
| `test_reduce_generated_noise_nonstationary` | Non-stationary | NumPy | Auto-detected | No |
| `test_reduce_generated_noise_batches` | Non-stationary | NumPy | Auto-detected | Yes (30000) |
| `test_reduce_torch_cpu_stationary` | Stationary | PyTorch | Auto-detected | Yes (30000) |
| `test_reduce_torch_cpu_non_stationary` | Non-stationary | PyTorch | Auto-detected | Yes (30000) |

Sources: [test_reduction.py:1-117]()

### Test Data and Noise Generation

All tests use a consistent data pipeline with the `assets/fish.wav` audio file and synthetic noise generated by `band_limited_noise`. The noise generation creates band-limited noise between 2000-12000 Hz with configurable amplitude, providing reproducible test conditions across different algorithm configurations.

The test functions validate that:
- Both stationary and non-stationary algorithms produce valid output
- PyTorch and NumPy backends generate consistent results
- Chunked processing maintains algorithm correctness
- Different noise input methods (provided vs. auto-detected) work properly

Sources: [test_reduction.py:8-16](), [test_reduction.py:28-30](), [test_reduction.py:42-44]()

## Continuous Integration Pipeline

The project uses a dual CI approach with both GitHub Actions and Travis CI to ensure comprehensive testing and quality assurance. This redundancy provides reliability and supports different aspects of the development workflow.

### CI/CD Architecture

```mermaid
flowchart TB
    subgraph "Trigger Events"
        PUSH["Push to Master"]
        PR["Pull Request"]
    end
    
    subgraph "GitHub Actions Pipeline"
        GHA_SETUP["Environment Setup<br/>Python 3.8, 3.9, 3.10"]
        GHA_DEPS["Dependency Installation<br/>pip install requirements.txt"]
        GHA_LINT["Code Linting<br/>flake8 syntax & style"]
        GHA_TEST["Test Execution<br/>pytest"]
    end
    
    subgraph "Travis CI Pipeline"
        TRAVIS_SETUP["Environment Setup<br/>Python 3.6"]
        TRAVIS_DEPS["Dependency Installation<br/>pip install requirements.txt"]
        TRAVIS_TEST["Test with Coverage<br/>pytest --cov=noisereduce/"]
        TRAVIS_COV["Coverage Reporting<br/>coveralls"]
    end
    
    PUSH --> GHA_SETUP
    PR --> GHA_SETUP
    PUSH --> TRAVIS_SETUP
    
    GHA_SETUP --> GHA_DEPS
    GHA_DEPS --> GHA_LINT
    GHA_LINT --> GHA_TEST
    
    TRAVIS_SETUP --> TRAVIS_DEPS
    TRAVIS_DEPS --> TRAVIS_TEST
    TRAVIS_TEST --> TRAVIS_COV
```

**CI Configuration Details**

| Platform | Python Versions | Key Features | Output |
|----------|----------------|--------------|---------|
| GitHub Actions | 3.8, 3.9, 3.10 | Multi-version testing, linting | Pass/fail status |
| Travis CI | 3.6 | Coverage analysis, legacy support | Coverage reports |

The GitHub Actions workflow includes comprehensive linting with `flake8`, checking for syntax errors (E9, F63, F7, F82) and enforcing code style standards with configurable complexity and line length limits.

Sources: [.github/workflows/python-package.yml:18-40](), [.travis.yml:4-11]()

### Quality Assurance Standards

The CI pipeline enforces several quality standards:

- **Code Syntax**: Critical syntax errors halt the build process
- **Style Compliance**: Line length limited to 127 characters, complexity checks enabled
- **Test Coverage**: All tests must pass with coverage reporting via coveralls
- **Multi-version Compatibility**: Testing across Python 3.6-3.10 ensures broad compatibility

The linting configuration treats syntax errors as build failures while allowing style warnings to pass, balancing code quality with development velocity.

Sources: [.github/workflows/python-package.yml:32-37](), [.travis.yml:7-9]()

## Contribution Guidelines

### Code Submission Process

1. **Environment Setup**: Install dependencies using `requirements.txt`
2. **Local Testing**: Run `pytest` to verify functionality
3. **Coverage Check**: Use `pytest --cov=noisereduce/` to ensure adequate test coverage
4. **Code Style**: Verify compliance with `flake8` standards
5. **Submit PR**: Create pull request against master branch
6. **CI Validation**: Ensure all automated checks pass

### Testing Requirements

New contributions must include appropriate test coverage. Test functions should follow the established pattern:
- Use `assets/fish.wav` for consistent audio input
- Generate synthetic noise with `band_limited_noise` 
- Test both algorithm variants (stationary/non-stationary)
- Include PyTorch backend testing where applicable
- Validate chunked processing for large audio files

### Code Quality Standards

- Maximum line length: 127 characters
- Maximum complexity: 10 (configurable)
- No critical syntax errors (E9, F63, F7, F82)
- Comprehensive test coverage for new functionality
- Documentation updates for API changes

Sources: [.github/workflows/python-package.yml:34-37](), [test_reduction.py:6-19]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [requirements.txt](requirements.txt)
- [test_reduction.py](test_reduction.py)

</details>



## Purpose and Scope

This document describes the testing framework used to validate the noisereduce library's noise reduction algorithms and functionality. The testing framework ensures reliability across different algorithm implementations, processing modes, and computational backends. 

For information about the CI/CD pipeline that runs these tests automatically, see [CI/CD Pipeline](#6.2). For details about the overall package structure and development setup, see [Package Architecture](#6.3).

## Test Suite Architecture

The testing framework is built around pytest and provides comprehensive validation of the core noise reduction functionality across multiple scenarios and backends.

### Test Framework Components

```mermaid
graph TB
    subgraph "Test Execution Layer"
        PYTEST["pytest"]
        COV["pytest-cov"]
        ORDERING["pytest-ordering"]
    end
    
    subgraph "Test Suite"
        MAIN_TESTS["test_reduction.py"]
        TEST_FUNCS["Test Functions"]
    end
    
    subgraph "Test Dependencies"
        SCIPY["scipy.io.wavfile"]
        NOISE_GEN["noisereduce.generate_noise"]
        NR_CORE["noisereduce core"]
    end
    
    subgraph "Test Assets"
        AUDIO_FILE["assets/fish.wav"]
        GENERATED_NOISE["band_limited_noise()"]
    end
    
    subgraph "Coverage Reporting"
        COVERAGE["coverage"]
        COVERALLS["python-coveralls"]
    end
    
    PYTEST --> MAIN_TESTS
    COV --> PYTEST
    ORDERING --> PYTEST
    
    MAIN_TESTS --> TEST_FUNCS
    TEST_FUNCS --> SCIPY
    TEST_FUNCS --> NOISE_GEN
    TEST_FUNCS --> NR_CORE
    
    SCIPY --> AUDIO_FILE
    NOISE_GEN --> GENERATED_NOISE
    
    COV --> COVERAGE
    COVERAGE --> COVERALLS
```

Sources: [requirements.txt:12-17](), [test_reduction.py:1-4](), [.travis.yml:6-9]()

## Test Categories

The test suite covers six primary testing scenarios, each validating different aspects of the noise reduction system:

| Test Function | Algorithm Type | Backend | Noise Input | Chunk Processing |
|---------------|----------------|---------|-------------|------------------|
| `test_reduce_generated_noise_stationary_with_noise_clip` | Stationary | NumPy/SciPy | Separate noise clip | No |
| `test_reduce_generated_noise_stationary_without_noise_clip` | Stationary | NumPy/SciPy | Embedded estimation | No |
| `test_reduce_generated_noise_nonstationary` | Non-stationary | NumPy/SciPy | Embedded estimation | No |
| `test_reduce_generated_noise_batches` | Non-stationary | NumPy/SciPy | Embedded estimation | Yes (30000 samples) |
| `test_reduce_torch_cpu_stationary` | Stationary | PyTorch | Embedded estimation | Yes (30000 samples) |
| `test_reduce_torch_cpu_non_stationary` | Non-stationary | PyTorch | Embedded estimation | Yes (30000 samples) |

Sources: [test_reduction.py:6-103]()

### Test Data Generation Pipeline

```mermaid
flowchart LR
    subgraph "Audio Loading"
        FISH_WAV["assets/fish.wav"]
        WAVFILE_READ["wavfile.read()"]
    end
    
    subgraph "Noise Generation"
        BAND_LIMITED["band_limited_noise()"]
        PARAMS["min_freq=2000<br/>max_freq=12000<br/>amplitude=10"]
    end
    
    subgraph "Signal Combination"
        AUDIO_DATA["Original Audio"]
        NOISE_SIGNAL["Generated Noise"]
        COMBINED["Audio + Noise"]
    end
    
    subgraph "Test Input Preparation"
        NOISE_CLIP["Noise Clip<br/>(2 seconds)"]
        FULL_AUDIO["Full Noisy Audio"]
    end
    
    FISH_WAV --> WAVFILE_READ
    WAVFILE_READ --> AUDIO_DATA
    
    BAND_LIMITED --> NOISE_SIGNAL
    PARAMS --> BAND_LIMITED
    
    AUDIO_DATA --> COMBINED
    NOISE_SIGNAL --> COMBINED
    COMBINED --> FULL_AUDIO
    
    NOISE_SIGNAL --> NOISE_CLIP
    NOISE_CLIP --> TEST_WITH_CLIP["test_*_with_noise_clip()"]
    FULL_AUDIO --> TEST_WITHOUT_CLIP["test_*_without_noise_clip()"]
```

Sources: [test_reduction.py:8-16](), [test_reduction.py:28-30]()

## Test Execution Patterns

### Standard Algorithm Testing

Each test follows a consistent pattern for validating the `reduce_noise` function:

1. **Audio Loading**: Load test audio from `assets/fish.wav` using `scipy.io.wavfile.read`
2. **Noise Generation**: Create band-limited noise using `band_limited_noise` with frequency range 2-12 kHz
3. **Signal Contamination**: Add generated noise to clean audio with amplitude factor of 10
4. **Noise Reduction**: Apply `nr.reduce_noise` with specific algorithm parameters
5. **Return Validation**: Ensure processed audio is returned successfully

Sources: [test_reduction.py:6-19](), [test_reduction.py:22-33]()

### PyTorch Backend Testing

PyTorch-specific tests validate GPU acceleration capabilities while maintaining algorithm compatibility:

```mermaid
graph TD
    subgraph "PyTorch Test Parameters"
        USE_TORCH["use_torch=True"]
        DEVICE_CPU["device='cpu'"]
        CHUNK_SIZE["chunk_size=30000"]
    end
    
    subgraph "Algorithm Variants"
        TORCH_STAT["test_reduce_torch_cpu_stationary()"]
        TORCH_NONSTAT["test_reduce_torch_cpu_non_stationary()"]
    end
    
    subgraph "Disabled CUDA Tests"
        CUDA_STAT["test_reduce_torch_cpu_stationary_cuda()"]
        CUDA_NONSTAT["test_reduce_torch_cpu_non_stationary_cuda()"]
        COMMENTED["# Commented out"]
    end
    
    USE_TORCH --> TORCH_STAT
    DEVICE_CPU --> TORCH_STAT
    CHUNK_SIZE --> TORCH_STAT
    
    USE_TORCH --> TORCH_NONSTAT
    DEVICE_CPU --> TORCH_NONSTAT
    CHUNK_SIZE --> TORCH_NONSTAT
    
    CUDA_STAT --> COMMENTED
    CUDA_NONSTAT --> COMMENTED
```

Sources: [test_reduction.py:64-75](), [test_reduction.py:92-103](), [test_reduction.py:78-89](), [test_reduction.py:106-117]()

## Running Tests

### Local Test Execution

Tests can be executed locally using pytest with coverage reporting:

```bash
pytest --cov=noisereduce/
```

The test configuration supports:
- **Coverage Analysis**: Tracks code coverage across the `noisereduce/` module
- **Test Ordering**: Uses `pytest-ordering` for deterministic test execution
- **Parallel Execution**: Compatible with pytest parallel execution plugins

Sources: [.travis.yml:7](), [requirements.txt:14-16]()

### Dependencies and Requirements

The testing framework requires the following packages:

| Package | Purpose | Version Constraint |
|---------|---------|-------------------|
| `pytest` | Test framework | `>=3.6` |
| `pytest-cov` | Coverage reporting | Latest |
| `pytest-ordering` | Test execution order | Latest |
| `coverage` | Coverage calculation | Latest |
| `python-coveralls` | Coverage publishing | Latest |

Sources: [requirements.txt:13-17]()

## Test Asset Management

### Audio Test Data

The test suite uses a single reference audio file located at `assets/fish.wav` which serves as the baseline clean audio for all noise reduction tests. This file is loaded consistently across all test functions using `scipy.io.wavfile.read`.

### Synthetic Noise Generation

All tests use programmatically generated noise via the `band_limited_noise` function from `noisereduce.generate_noise`. This approach ensures:
- **Reproducible Results**: Consistent noise characteristics across test runs
- **Controlled Parameters**: Precise frequency range (2-12 kHz) and amplitude control
- **Scalable Testing**: Automatic adaptation to different audio lengths

Sources: [test_reduction.py:8-9](), [test_reduction.py:13-14](), [noisereduce.generate_noise]()

## Coverage Reporting Integration

The testing framework integrates with coverage reporting tools for continuous quality monitoring:

```mermaid
flowchart TD
    subgraph "Local Development"
        PYTEST_COV["pytest --cov=noisereduce/"]
        LOCAL_REPORT["Coverage Report"]
    end
    
    subgraph "CI Environment"
        TRAVIS_PYTEST["Travis: pytest --cov=noisereduce/"]
        COVERALLS_UPLOAD["coveralls"]
    end
    
    subgraph "Coverage Analysis"
        MODULE_COV["noisereduce/ Module Coverage"]
        FUNC_COV["Function-level Coverage"]
        LINE_COV["Line-level Coverage"]
    end
    
    PYTEST_COV --> LOCAL_REPORT
    TRAVIS_PYTEST --> COVERALLS_UPLOAD
    
    PYTEST_COV --> MODULE_COV
    TRAVIS_PYTEST --> MODULE_COV
    
    MODULE_COV --> FUNC_COV
    MODULE_COV --> LINE_COV
```

Sources: [.travis.yml:7-9](), [requirements.txt:13-17]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.travis.yml](.travis.yml)

</details>



This document covers the automated testing, packaging, and deployment workflows for the noisereduce library. The CI/CD pipeline ensures code quality through automated testing and enables seamless package distribution to PyPI. For information about running tests locally and the testing framework structure, see [Testing Framework](#6.1). For details about the overall package structure and development setup, see [Package Architecture](#6.3).

## Overview

The noisereduce project uses a dual CI/CD approach combining Travis CI for test execution and coverage reporting with GitHub Actions for multi-version testing and automated package publishing. This setup provides comprehensive quality assurance and streamlined release management.

## CI/CD Architecture

```mermaid
flowchart TD
    DEV["Developer Push/PR"] --> GITHUB_CI["GitHub Actions python-package.yml"]
    DEV --> TRAVIS["Travis CI .travis.yml"]
    
    GITHUB_CI --> LINT["flake8 Linting"]
    GITHUB_CI --> MATRIX_TEST["Matrix Testing Python 3.8-3.10"]
    
    TRAVIS --> PYTEST_COV["pytest with Coverage"]
    TRAVIS --> COVERALLS["Coveralls Reporting"]
    
    RELEASE["GitHub Release"] --> PUBLISH_WORKFLOW["GitHub Actions python-publish.yml"]
    PUBLISH_WORKFLOW --> BUILD_PKG["python -m build"]
    BUILD_PKG --> PYPI["PyPI Publication"]
    
    MATRIX_TEST --> TEST_RESULTS["Test Results"]
    PYTEST_COV --> TEST_RESULTS
    TEST_RESULTS --> MERGE_DECISION["Merge Decision"]
```

Sources: [.travis.yml:1-12](), [.github/workflows/python-package.yml:1-41](), [.github/workflows/python-publish.yml:1-41]()

## Travis CI Pipeline

The Travis CI configuration provides focused testing with coverage reporting for the primary development workflow.

### Travis Configuration

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| Language | `python` | Python project setup |
| OS | `linux` | Ubuntu environment |
| Python Version | `3.6` | Target Python version |
| Test Command | `pytest --cov=noisereduce/` | Run tests with coverage |
| Coverage Upload | `coveralls` | Upload coverage metrics |

The Travis pipeline executes a streamlined workflow focused on coverage analysis:

```mermaid
flowchart LR
    TRIGGER["Code Push"] --> SETUP["Travis Environment Setup"]
    SETUP --> INSTALL["pip install -r requirements.txt"]
    INSTALL --> TEST["pytest --cov=noisereduce/"]
    TEST --> COVERAGE["coveralls Upload"]
    
    TEST --> PASS["Tests Pass"]
    TEST --> FAIL["Tests Fail"]
    
    PASS --> COVERAGE
    FAIL --> BUILD_FAILURE["Build Failure"]
```

Sources: [.travis.yml:1-12]()

## GitHub Actions Workflows

GitHub Actions handles both continuous integration testing and automated package publishing through two distinct workflows.

### Multi-Version Testing Workflow

The `python-package.yml` workflow provides comprehensive testing across multiple Python versions:

```mermaid
flowchart TD
    PUSH_PR["Push to master or PR"] --> CHECKOUT["actions/checkout@v3"]
    CHECKOUT --> MATRIX_SETUP["Matrix Strategy Setup"]
    
    MATRIX_SETUP --> PY38["Python 3.8 Environment"]
    MATRIX_SETUP --> PY39["Python 3.9 Environment"]
    MATRIX_SETUP --> PY310["Python 3.10 Environment"]
    
    PY38 --> DEPS38["Install Dependencies"]
    PY39 --> DEPS39["Install Dependencies"]
    PY310 --> DEPS310["Install Dependencies"]
    
    DEPS38 --> LINT38["flake8 Linting"]
    DEPS39 --> LINT39["flake8 Linting"]
    DEPS310 --> LINT310["flake8 Linting"]
    
    LINT38 --> TEST38["pytest Execution"]
    LINT39 --> TEST39["pytest Execution"]
    LINT310 --> TEST310["pytest Execution"]
```

The workflow configuration includes:
- **Trigger Events**: Push to `master` branch and pull requests [.github/workflows/python-package.yml:6-10]()
- **Matrix Strategy**: Tests across Python 3.8, 3.9, and 3.10 [.github/workflows/python-package.yml:18-19]()
- **Linting Rules**: Syntax errors (E9,F63,F7,F82) as failures, complexity warnings as non-blocking [.github/workflows/python-package.yml:33-37]()

Sources: [.github/workflows/python-package.yml:1-41]()

### Package Publishing Workflow

The `python-publish.yml` workflow automates PyPI package distribution:

```mermaid
flowchart LR
    RELEASE_EVENT["GitHub Release Published"] --> CHECKOUT_PUBLISH["actions/checkout@v3"]
    MANUAL_TRIGGER["workflow_dispatch"] --> CHECKOUT_PUBLISH
    
    CHECKOUT_PUBLISH --> PYTHON_SETUP["actions/setup-python@v3"]
    PYTHON_SETUP --> INSTALL_BUILD["pip install build"]
    INSTALL_BUILD --> BUILD_PACKAGE["python -m build"]
    BUILD_PACKAGE --> PYPI_PUBLISH["pypa/gh-action-pypi-publish"]
    
    PYPI_PUBLISH --> PYPI_TOKEN["PYPI_API_TOKEN Secret"]
    PYPI_TOKEN --> PACKAGE_UPLOAD["Package Upload to PyPI"]
```

Key publishing configuration:
- **Trigger Conditions**: GitHub release publication or manual dispatch [.github/workflows/python-publish.yml:11-14]()
- **Build Tool**: Uses Python `build` module for standards-compliant packaging [.github/workflows/python-publish.yml:34-35]()
- **Authentication**: PyPI API token stored as GitHub secret [.github/workflows/python-publish.yml:39-40]()

Sources: [.github/workflows/python-publish.yml:1-41]()

## Testing Integration

The CI/CD pipeline integrates with the project's testing framework through specific file dependencies and execution patterns:

| Pipeline | Test Execution | Coverage | Dependencies |
|----------|---------------|----------|--------------|
| Travis CI | `pytest --cov=noisereduce/` | Coveralls integration | `requirements.txt` |
| GitHub Actions | `pytest` | None | `requirements.txt` + flake8 |

### Dependency Management

Both pipelines use a consistent dependency installation pattern:

```mermaid
flowchart LR
    REQ_CHECK["Check requirements.txt exists"] --> PIP_UPGRADE["python -m pip install --upgrade pip"]
    PIP_UPGRADE --> INSTALL_DEPS["pip install -r requirements.txt"]
    INSTALL_DEPS --> TOOL_DEPS["Install pipeline-specific tools"]
    
    TOOL_DEPS --> TRAVIS_TOOLS["Travis: coveralls"]
    TOOL_DEPS --> GITHUB_TOOLS["GitHub: flake8, pytest, build"]
```

Sources: [.travis.yml:10-11](), [.github/workflows/python-package.yml:28-31](), [.github/workflows/python-publish.yml:30-33]()

## Pipeline Coordination

The multiple CI/CD systems work together to provide comprehensive quality assurance:

### Quality Gates

1. **Code Quality**: flake8 linting catches syntax errors and style violations
2. **Compatibility**: Matrix testing ensures cross-version Python support  
3. **Functionality**: pytest execution validates core functionality
4. **Coverage**: Travis CI tracks test coverage metrics
5. **Distribution**: Automated publishing maintains release consistency

### Workflow Triggers

| Event | Travis CI | GitHub Actions Testing | GitHub Actions Publishing |
|-------|-----------|----------------------|--------------------------|
| Push to master | ✓ | ✓ | ✗ |
| Pull Request | ✓ | ✓ | ✗ |
| GitHub Release | ✗ | ✗ | ✓ |
| Manual Trigger | ✗ | ✗ | ✓ |

Sources: [.travis.yml:1-12](), [.github/workflows/python-package.yml:6-10](), [.github/workflows/python-publish.yml:11-14]()

---

# Page: Package Architecture

# Package Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [noisereduce/spectralgate/__init__.py](noisereduce/spectralgate/__init__.py)
- [noisereduce/utils.py](noisereduce/utils.py)
- [setup.py](setup.py)

</details>



This document provides an overview of the internal package structure, module organization, and utility functions within the noisereduce codebase. It is intended for maintainers and contributors who need to understand how the codebase is organized and how different modules interact with each other.

For information about the testing framework and CI/CD pipeline, see [Testing Framework](#6.1) and [CI/CD Pipeline](#6.2). For user-facing API documentation, see [Core API Reference](#3.1).

## Package Structure Overview

The noisereduce package follows a hierarchical module organization with clear separation between user-facing APIs, core processing engines, and utility functions.

### Top-Level Package Organization

```mermaid
graph TB
    subgraph "noisereduce/"
        INIT["__init__.py<br/>Main API Export"]
        REDUCE["reduce_noise.py<br/>Primary Interface"]
        UTILS["utils.py<br/>Data Conversion"]
        PLOTTING["plotting.py<br/>Visualization"]
        GENERATE["generate_noise.py<br/>Test Support"]
    end
    
    subgraph "noisereduce/spectralgate/"
        SG_INIT["__init__.py<br/>Algorithm Exports"]
        STATIONARY["stationary.py<br/>SpectralGateStationary"]
        NONSTATIONARY["nonstationary.py<br/>SpectralGateNonStationary"]
        STREAMED["streamed_torch_gate.py<br/>StreamedTorchGate"]
    end
    
    subgraph "noisereduce/torchgate/"
        TG_INIT["__init__.py<br/>PyTorch Interface"]
        TORCHGATE["torchgate.py<br/>TorchGate Class"]
    end
    
    INIT --> SG_INIT
    INIT --> TG_INIT
    REDUCE --> STATIONARY
    REDUCE --> NONSTATIONARY
    REDUCE --> STREAMED
```

Sources: [setup.py:6-8](), [noisereduce/spectralgate/__init__.py:1-10]()

## Module Import Strategy

The package uses conditional imports to handle optional dependencies, particularly PyTorch integration. This allows the core functionality to work without PyTorch while enabling advanced features when available.

### Conditional Import Mechanism

```mermaid
flowchart TD
    IMPORT_START["Import Process Start"]
    
    IMPORT_START --> CORE_IMPORTS["Import Core Modules<br/>SpectralGateStationary<br/>SpectralGateNonStationary"]
    
    CORE_IMPORTS --> TORCH_CHECK{"Check torch availability"}
    
    TORCH_CHECK -->|"torch available"| TORCH_IMPORT["Import StreamedTorchGate<br/>Set TORCH_AVAILABLE = True"]
    TORCH_CHECK -->|"ImportError"| SKIP_TORCH["Set TORCH_AVAILABLE = False<br/>Skip torch imports"]
    
    TORCH_IMPORT --> COMPLETE["Module Ready"]
    SKIP_TORCH --> COMPLETE
    
    COMPLETE --> API_LAYER["Expose algorithms via<br/>reduce_noise function"]
```

The import logic in `spectralgate/__init__.py` demonstrates graceful degradation:

| Import Status | Available Algorithms | Functionality |
|---------------|---------------------|---------------|
| Core only | `SpectralGateStationary`, `SpectralGateNonStationary` | CPU-based processing |
| With PyTorch | All algorithms + `StreamedTorchGate` | GPU acceleration available |

Sources: [noisereduce/spectralgate/__init__.py:3-10]()

## Package Configuration and Dependencies

The package configuration defines core dependencies and optional extras for enhanced functionality.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core Dependencies"
        SCIPY["scipy<br/>Signal Processing"]
        NUMPY["numpy<br/>Array Operations"]
        MATPLOTLIB["matplotlib<br/>Visualization"]
        TQDM["tqdm<br/>Progress Bars"]
        JOBLIB["joblib<br/>Parallel Processing"]
    end
    
    subgraph "Optional Dependencies"
        TORCH["torch>=1.9.0<br/>GPU Acceleration"]
    end
    
    subgraph "Package Metadata"
        NAME["noisereduce"]
        VERSION["3.0.3"]
        LICENSE["MIT"]
        PYTHON["Python 3"]
    end
    
    SCIPY --> CORE_FUNCS["Core Processing Functions"]
    NUMPY --> CORE_FUNCS
    MATPLOTLIB --> VIZ["Visualization Features"]
    TQDM --> UI["User Interface"]
    JOBLIB --> PARALLEL["Parallel Processing"]
    
    TORCH --> GPU_FUNCS["GPU-Accelerated Processing"]
    
    NAME --> PKG_ID["Package Identity"]
    VERSION --> PKG_ID
    LICENSE --> PKG_ID
```

The `setup.py` configuration uses the following structure:

| Configuration Element | Value | Purpose |
|----------------------|-------|---------|
| `install_requires` | Core scientific stack | Basic functionality |
| `extras_require["PyTorch"]` | `torch>=1.9.0` | GPU acceleration |
| `find_packages()` | Auto-discovery | Include all submodules |
| Classifiers | Scientific computing | Package categorization |

Sources: [setup.py:24-28]()

## Utility Module Organization

The `utils.py` module provides data conversion functions that bridge different audio data formats commonly used in audio processing workflows.

### Data Conversion Functions

```mermaid
graph LR
    subgraph "Audio Data Types"
        INT16["int16<br/>WAV format<br/>Range: -32768 to 32767"]
        FLOAT32["float32<br/>Processing format<br/>Range: -1.0 to 1.0"]
    end
    
    subgraph "Conversion Functions"
        TO_FLOAT["int16_to_float32()<br/>Division by 32768"]
        TO_INT["float32_to_int16()<br/>Multiplication by 32767"]
    end
    
    subgraph "Validation"
        RANGE_CHECK["Value range validation"]
        NORMALIZATION["Auto-normalization"]
    end
    
    INT16 --> TO_FLOAT
    TO_FLOAT --> FLOAT32
    FLOAT32 --> TO_INT
    TO_INT --> INT16
    
    TO_FLOAT --> RANGE_CHECK
    TO_INT --> NORMALIZATION
```

The utility functions implement safe type conversion with validation:

| Function | Input Type | Output Type | Validation |
|----------|------------|-------------|------------|
| `int16_to_float32` | `int16` | `float32` | Checks max value ≤ 32768 |
| `float32_to_int16` | `float32` | `int16` | Auto-normalizes if max > 1 |

Sources: [noisereduce/utils.py:4-16]()

## Algorithm Module Structure

The spectralgate subpackage organizes the core noise reduction algorithms with a clean separation between stationary and non-stationary approaches.

### Algorithm Class Hierarchy

```mermaid
classDiagram
    class SpectralGateStationary {
        +noise_profile_estimation()
        +threshold_calculation()
        +mask_application()
    }
    
    class SpectralGateNonStationary {
        +adaptive_thresholding()
        +time_smoothing()
        +sigmoid_masking()
    }
    
    class StreamedTorchGate {
        +gpu_operations()
        +tensor_processing()
        +batch_handling()
    }
    
    note for SpectralGateStationary "Fixed noise characteristics"
    note for SpectralGateNonStationary "Time-varying noise adaptation"
    note for StreamedTorchGate "GPU-accelerated processing"
```

Each algorithm class is designed for specific noise characteristics and computational requirements:

| Algorithm Class | Use Case | Computational Approach |
|-----------------|----------|------------------------|
| `SpectralGateStationary` | Constant background noise | Statistical thresholding |
| `SpectralGateNonStationary` | Time-varying noise | Adaptive masking |
| `StreamedTorchGate` | GPU acceleration needed | PyTorch tensor operations |

Sources: [noisereduce/spectralgate/__init__.py:1-2](), [noisereduce/spectralgate/__init__.py:9]()

## Package Versioning and Metadata

The package follows semantic versioning and includes comprehensive metadata for distribution and categorization.

### Package Metadata Structure

| Metadata Field | Value | Purpose |
|----------------|-------|---------|
| `name` | `"noisereduce"` | PyPI package identifier |
| `version` | `"3.0.3"` | Semantic version number |
| `description` | Spectral Gating description | Short package summary |
| `author` | `"Tim Sainburg"` | Package maintainer |
| `license` | `"MIT"` | License type |
| `url` | GitHub repository | Source code location |

The classifiers provide detailed categorization for package discovery:
- Programming Language: Python 3
- License: BSD License (note: conflicts with MIT in license field)
- Operating System: OS Independent
- Intended Audience: Science/Research
- Topic: Education, Scientific/Engineering

Sources: [setup.py:9-23]()