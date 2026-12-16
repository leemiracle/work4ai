<!-- source: DeepWiki mcp.deepwiki.com · repo kwai/DouZero · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide will walk you through the process of setting up DouZero, a reinforcement learning framework for the DouDizhu card game. You'll learn how to install the necessary dependencies, configure your environment, and prepare for training and evaluation. For information about training your models, see [Training Guide](#4), and for evaluation procedures, see [Evaluation Guide](#5).

## System Requirements

Before installing DouZero, ensure your system meets the following requirements:

### Hardware Requirements
- **For Training**: CUDA-capable GPU recommended
- **For Evaluation**: GPU recommended but CPU is usable (slower)

### Software Requirements
- **Python**: Version 3.6 or higher
- **CUDA**: Required for GPU training
- **Operating System**: Linux (recommended), Windows (with limitations)

```mermaid
graph TD
    subgraph "Software Requirements"
        A["Python 3.6+"]
        B["CUDA Toolkit"] 
        C["PyTorch 1.6+"]
        D["RLCard"]
    end
    
    A --> E["DouZero"]
    B --> C
    C --> E
    D --> E
    
    subgraph "Hardware Options"
        F["GPU Setup (Recommended)"]
        G["CPU-only Setup (Limited)"]
    end
    
    F --> E
    G --> E
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
```

Sources: [setup.py:24](), [requirements.txt:1-4](), [README.md:72-74]()

## Installation

DouZero can be installed through either pip or directly from source.

### Option 1: Installation via PyPI (Recommended)

The most straightforward way to install DouZero is through pip:

```bash
pip3 install douzero
```

For users in China who may experience slow download speeds, you can use the Tsinghua University mirror:

```bash
pip3 install douzero -i https://pypi.tuna.tsinghua.edu.cn/simple
```

Sources: [README.md:84-91]()

### Option 2: Installation from Source

If you want the latest (potentially unstable) version or plan to modify the code:

1. Clone the repository:
```bash
git clone https://github.com/kwai/DouZero.git
```

2. Install dependencies:
```bash
cd douzero
pip3 install -r requirements.txt
```

3. Install the package in development mode:
```bash
pip3 install -e .
```

Sources: [README.md:76-78](), [README.md:79-83](), [README.md:92-95]()

## Installation Workflow

The diagram below illustrates the DouZero installation workflow:

```mermaid
flowchart TD
    A["Start Installation"] --> B{"Choose Installation Method"}
    
    B -->|"PyPI (Stable)"| C["pip install douzero"]
    B -->|"From Source (Latest)"| D["git clone repository"]
    
    C -->|"In China?"| E{"Yes/No"}
    E -->|"Yes"| F["Use Tsinghua Mirror"]
    E -->|"No"| G["Default PyPI"]
    
    D --> H["Install Dependencies"]
    H --> I["pip install -e ."]
    
    F --> J["Installation Complete"]
    G --> J
    I --> J
    
    J --> K["Ready for Training/Evaluation"]
```

Sources: [README.md:76-95]()

## Package Dependencies

DouZero depends on the following Python packages:

| Dependency | Purpose | Minimum Version |
|------------|---------|----------------|
| PyTorch    | Deep learning framework | 1.6.0 |
| RLCard     | Card game environment | - |
| GitPython  | Git integration for experiments | - |
| gitdb2     | Git database interface | - |

Sources: [requirements.txt:1-4](), [setup.py:20-23]()

## Platform-Specific Considerations

### Linux (Recommended)
Linux is the recommended platform for DouZero, especially for training with GPUs. All features are fully supported.

### Windows
Windows users can use DouZero with some limitations:

- **CPU-only for Actors**: Windows cannot use GPU for actor processes due to multiprocessing limitations on CUDA tensors
- **Training with GPU**: Still possible to use GPU for training but not for simulation
- **Evaluation**: Fully supported on both CPU and GPU

```mermaid
graph TD
    subgraph "Platform Compatibility"
        A["Linux"]
        B["Windows"]
    end
    
    A -->|"Full Support"| C["GPU Training"]
    A -->|"Full Support"| D["GPU Simulation"]
    A -->|"Full Support"| E["Evaluation"]
    
    B -->|"Full Support"| F["GPU Training"]
    B -->|"Not Supported"| G["GPU Simulation"]
    B -->|"Full Support"| H["Evaluation"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

Sources: [README.md:96](), [README.md:207-208]()

## Directory Structure

After installation, you should have access to the following main components:

| Component | Description |
|-----------|-------------|
| `train.py` | Script for training DouZero agents |
| `evaluate.py` | Script for evaluating agent performance |
| `generate_eval_data.py` | Script for generating evaluation data |
| `douzero/` | Core package containing game environment, training system, etc. |
| `baselines/` | Location for pre-trained models |

Sources: [README.md:98-104](), [README.md:165-171]()

## Verifying Your Installation

To verify that DouZero has been installed correctly, you can run a simple test by checking the version:

```python
import douzero
print(douzero.__version__)  # Should print the current version number
```

## Next Steps

After successfully installing DouZero, you can:

1. **Download Pre-trained Models**: Available at [Google Drive](https://drive.google.com/drive/folders/1NmM2cXnI5CIWHaLJeoDZMiwt6lOTV_UB?usp=sharing) or [百度网盘](https://pan.baidu.com/s/18g-JUKad6D8rmBONXUDuOQ) (提取码: 4624)
2. **Start Training**: See the [Training Guide](#4) for detailed instructions
3. **Evaluate Models**: Refer to the [Evaluation Guide](#5)

## Troubleshooting

### Common Issues

#### 1. CUDA Issues
If you encounter CUDA-related errors, ensure that:
- Your CUDA installation is compatible with your PyTorch version
- Your GPU drivers are up to date

#### 2. Windows Multiprocessing Issues
Windows users may encounter `operation not supported` errors when trying to use GPUs for actor processes. This is a known limitation as multiprocessing on CUDA tensors is not supported in Windows.

Workaround: Use the CPU for actors by adding the `--actor_device_cpu` flag when running training scripts.

```bash
python3 train.py --actor_device_cpu
```

#### 3. Import Errors
If you encounter import errors, ensure that:
- All dependencies are correctly installed
- You're using Python 3.6 or higher
- The package was installed correctly

Sources: [README.md:207-208](), [README.md:117-120]()

## Command Line Reference

For quick reference, here are the basic commands to get started:

### Training
```bash
# Basic training with GPU
python3 train.py

# Training with CPU only
python3 train.py --actor_device_cpu --training_device cpu
```

### Evaluation
```bash
# Generate evaluation data
python3 generate_eval_data.py

# Run evaluation
python3 evaluate.py --landlord [MODEL] --landlord_up [MODEL] --landlord_down [MODEL]
```

Replace `[MODEL]` with `random`, `rlcard`, or the path to a pre-trained model.

Sources: [README.md:100-102](), [README.md:117-124](), [README.md:174-176](), [README.md:182-184]()

With this guide, you should now be ready to start using DouZero for reinforcement learning in the DouDizhu card game. Refer to the more detailed [Training Guide](#4) and [Evaluation Guide](#5) pages for in-depth information on those topics.

---

